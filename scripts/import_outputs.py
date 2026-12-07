"""Refresh the website's outputs archive from an Excel workbook or Google Sheet."""

import argparse
from datetime import date, datetime, time
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException


ARCHIVE = Path(__file__).resolve().parents[1] / "src/content/outputs/archive.md"
COLUMNS = {
    "date": "date",
    "title": "title",
    "type": "type",
    "venue": "event / publisher / journal",
    "location": "where",
    "contributors": "authors/presenters",
    "href": "link",
}
REQUIRED = ("date", "title", "type")
IDENTITY_FIELDS = (*REQUIRED, "venue")


def open_source(source):
    if "://" not in source:
        return Path(source).expanduser()

    url = urlsplit(source)
    sheet = re.match(r"/spreadsheets/d/([\w-]+)(?:/|$)", url.path, re.ASCII)
    if url.scheme != "https" or url.netloc != "docs.google.com" or not sheet:
        raise ValueError("use a local .xlsx file or a Google Sheets sharing URL")
    workbook_id = sheet[1]
    export = f"https://docs.google.com/spreadsheets/d/{workbook_id}/export?format=xlsx"
    try:
        with urlopen(export, timeout=30) as response:
            if response.headers.get_content_type() == "text/html":
                raise ValueError("Google returned a web page instead of an Excel file")
            return BytesIO(response.read())
    except (URLError, ValueError) as error:
        raise ValueError(
            f"Google Sheets download failed ({error}). "
            "Check sharing access or download the .xlsx and import it locally."
        ) from error


def clean_text(value):
    return " ".join(value.split())


def read_cell(field, cell):
    value = cell.value
    if cell.data_type in {"f", "e"}:
        raise ValueError("use a literal value in place of a formula or spreadsheet error")
    if field == "date" and isinstance(value, date):
        if isinstance(value, datetime):
            if value.time() != time():
                raise ValueError("use a date without a time")
            value = value.date()
        return value.isoformat()
    if value is not None and not isinstance(value, str):
        expected = "an Excel date or YYYY-MM-DD" if field == "date" else "text"
        raise ValueError(f"use {expected}")

    value = clean_text(value or "")
    if field == "date" and value:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError("use an Excel date or YYYY-MM-DD")
        return date.fromisoformat(value).isoformat()
    if field == "href":
        target = cell.hyperlink.target if cell.hyperlink else None
        if cell.hyperlink and not target:
            raise ValueError("use a link to a public web page or leave the cell blank")
        if target and value.startswith(("http://", "https://")) and value != target:
            raise ValueError("the displayed URL and hyperlink destination differ")
        value = target or value
        if value:
            parsed = urlsplit(value)
            if (
                parsed.scheme not in {"http", "https"}
                or not parsed.hostname
                or parsed.username is not None
                or re.search(r"[\s\x00-\x1f\x7f\\]", value)
            ):
                raise ValueError("use a full HTTP or HTTPS URL or leave the cell blank")
            _ = parsed.port  # Reject invalid ports before publishing the URL.
    return value


def read_outputs(sheet):
    rows = sheet.iter_rows()
    headers = {}
    for index, cell in enumerate(next(rows, ())):
        header = clean_text(cell.value).casefold() if isinstance(cell.value, str) else ""
        if header in COLUMNS.values():
            if header in headers:
                raise ValueError(f"{sheet.title}!{cell.coordinate}: duplicate header {header!r}")
            headers[header] = index
    missing = [header for header in COLUMNS.values() if header not in headers]
    if missing:
        raise ValueError(f"{sheet.title}: missing headers in row 1: {', '.join(missing)}")

    entries = {}
    for row_number, row in enumerate(rows, start=2):
        entry = {}
        for field, header in COLUMNS.items():
            cell = row[headers[header]]
            try:
                value = read_cell(field, cell)
            except ValueError as error:
                raise ValueError(f"{sheet.title}!{cell.coordinate} ({header}): {error}") from error
            if value:
                entry[field] = value
        if not entry:
            continue
        for field in REQUIRED:
            if field not in entry:
                cell = row[headers[COLUMNS[field]]]
                raise ValueError(f"{sheet.title}!{cell.coordinate}: {field} is required")

        identity = tuple(entry.get(field, "").casefold() for field in IDENTITY_FIELDS)
        if identity in entries:
            first_row, _ = entries[identity]
            raise ValueError(
                f"{sheet.title}: rows {first_row} and {row_number} describe the same output "
                "(date, title, type and event / publisher / journal)"
            )
        entries[identity] = row_number, entry

    # Sort by descending date, then by title, type and venue independent of sheet row order.
    ordered_keys = sorted(
        entries, key=lambda key: (-date.fromisoformat(key[0]).toordinal(), *key[1:])
    )
    return [entries[key][1] for key in ordered_keys]


def render_archive(entries):
    if not entries:
        return "---\noutputs: []\n---\n"
    lines = ["---", "outputs:"]
    for entry in entries:
        for index, (key, value) in enumerate(entry.items()):
            prefix = "  - " if index == 0 else "    "
            lines.append(f"{prefix}{key}: {json.dumps(value, ensure_ascii=False)}")
    return "\n".join([*lines, "---", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="local .xlsx path or Google Sheets sharing URL")
    parser.add_argument("--sheet", help="worksheet name (defaults to the first worksheet)")
    parser.add_argument("--dry-run", action="store_true", help="validate without writing files")
    args = parser.parse_args()

    try:
        workbook = load_workbook(open_source(args.source))
        try:
            if args.sheet is not None and args.sheet not in workbook.sheetnames:
                raise ValueError(f"worksheet {args.sheet!r} not found")
            sheet = workbook.worksheets[0] if args.sheet is None else workbook[args.sheet]
            entries = read_outputs(sheet)
        finally:
            workbook.close()

        archive = render_archive(entries).encode("utf-8")
        if ARCHIVE.exists() and ARCHIVE.read_bytes() == archive:
            print(f"Unchanged ({len(entries)} outputs).")
        elif args.dry_run:
            print(f"Would update {ARCHIVE.name} with {len(entries)} outputs.")
        else:
            ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=ARCHIVE.parent) as directory:
                staged = Path(directory) / "archive.tmp"
                staged.write_bytes(archive)
                staged.replace(ARCHIVE)
            print(f"Updated {ARCHIVE.name} with {len(entries)} outputs.")
    except (BadZipFile, InvalidFileException, ParseError, OSError, ValueError) as error:
        parser.exit(1, f"Import failed: {error}\n")


if __name__ == "__main__":
    main()
