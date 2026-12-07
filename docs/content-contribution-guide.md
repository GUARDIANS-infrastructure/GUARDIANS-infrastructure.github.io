# Content Contribution Guide

This guide is for contributors adding or updating website content. The goal is to end with one or more valid Markdown files in `src/content/` that can be reviewed, committed, and built without schema errors.

## Contribution Paths

### Technical contributors

Use this path if you are comfortable with Git and can run the site locally.

1. Clone the repository if needed, then create a feature branch from the latest `origin/develop` (see [Branch and release workflow](#branch-and-release-workflow)).
2. Run `pnpm install` if dependencies are not installed.
3. Copy an existing Markdown file from the matching `src/content/...` directory. For the outputs archive, use the [spreadsheet workflow](#outputs-and-engagements).
4. Rename the file using a short lowercase slug, for example `new-tool-name.md`.
5. Edit only the frontmatter between the opening and closing `---` lines.
6. Use controlled vocabulary values exactly as listed in this guide or in `src/data/vocabularies.ts`.
7. Preview with `pnpm dev`, format the changed files, and run `pnpm build`.
8. Commit the content and any supporting assets or data changes, then push the feature branch.
9. Open a pull request with `develop` as the base branch. After review and merge, check the development preview before releasing through a separate `develop` → `main` pull request.

Use `pnpm dev` if you want to preview the page locally while editing.

### Non-technical contributors

Use this path if you do not want to clone or run the website.

1. Choose the relevant content type: activity item, catalogue item, or partner contribution.
2. Fill in the matching template below in a plain text document, email, issue, or shared document.
3. Use the controlled vocabulary values exactly where possible.
4. If a controlled value is missing, write the closest value and add a note explaining the new value needed.
5. Send the draft to a website maintainer.
6. The maintainer will prepare the content on a feature branch, validate it, and follow the same review and release workflow below.

Do not worry about exact file naming if you are not editing the repository directly. The maintainer can choose the final slug.

## Branch and Release Workflow

Use `feature branch` → `develop` → `main` for content, code, and documentation changes. Make edits on a feature branch; use `develop` for integration and preview, and `main` for production releases.

1. Start with a clean working tree and fetch the latest remote branches. Create a descriptively named feature branch from `origin/develop`, for example:

   ```bash
   git fetch origin
   git switch --no-track -c content/add-news origin/develop
   ```

2. Make and preview the changes locally. Run Prettier on the changed files, run the linter if one is configured, and run `pnpm build`. Before the first commit of the day, review overall site integrity as described in the [implementation brief](design/02.implementation-brief.md).
3. Review the diff and commit the required files, including any new assets. Push the feature branch (for the example above, `git push -u origin content/add-news`).
4. Open a pull request from the feature branch into `develop`. Describe the changes and validation performed. Resolve review feedback and any merge conflicts on the feature branch, then merge once approved.
5. Wait for the Cloudflare Pages deployment of `develop`, then review the [development preview](https://guardians-infrastructure-github-io.pages.dev/). Check the affected pages, links, filters, and mobile layout as appropriate. Make follow-up fixes through feature branches into `develop`.
6. When the changes in `develop` are ready for production, open a separate pull request with `main` as the base and `develop` as the source. Review the complete release diff, including any other changes accumulated in `develop`, and merge after approval and successful checks.
7. The merge into `main` triggers the GitHub Pages production deployment. Confirm the deployment succeeds and check the published pages. Start subsequent work from the updated `origin/develop`.

## Content Locations

- Activity items: `src/content/activity/`
- Catalogue items: `src/content/catalogue/`
- Partner contribution cards: `src/content/partner-contributions/`
- Outputs and engagements: `src/content/outputs/archive.md` (generated from the [outputs spreadsheet](#outputs-and-engagements))

Activity, catalogue and partner contribution items each have one Markdown file. These files use frontmatter only. The outputs archive stores all spreadsheet rows in one generated Markdown file.

## Outputs and Engagements

The Outputs and engagements page at `/about/outputs` archives presentations, posters, reports, publications and related public activities. Keep the spreadsheet as the source of truth and make corrections there before running the importer.

### Spreadsheet specification

The initial workbook uses the following seven headers in row 1. Keep all seven headers even when some columns contain no data. Column order can change. Use one row per output or engagement, and keep the worksheet to material ready for the public website. The importer reads the first worksheet by default. To use another tab, pass `--sheet` with its exact name.

| Header                        | Cell required | Convention                                                                                                                                             |
| ----------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `date`                        | Yes           | Use a spreadsheet date without a time, or literal text in `YYYY-MM-DD` format. Use the start date for a multi-day engagement.                          |
| `title`                       | Yes           | Use the public title as plain text.                                                                                                                    |
| `type`                        | Yes           | Reuse existing labels such as `conference presentation`, `invited presentation`, `poster`, `report`, `paper`, `webinar` or `news item` where they fit. |
| `event / publisher / journal` | No            | Give the event, publisher or journal name as it should appear on the site.                                                                             |
| `where`                       | No            | Give the location or `online` if applicable.                                                                                                           |
| `authors/presenters`          | No            | List names in credit order as plain text. Use commas between names.                                                                                    |
| `link`                        | No            | Use one public `https://` or `http://` URL. A cell hyperlink is supported. URLs entered as plain text travel reliably between Excel and Google Sheets. |

Use literal values and unmerged cells. Blank rows and additional columns are ignored. Hidden or filtered rows in the selected worksheet are still imported. Whitespace is trimmed and repeated whitespace is collapsed. Optional cells can be left blank.

The importer identifies duplicate rows by the combination of `date`, `title`, `type`, and `event / publisher / journal` after normalising whitespace and case. It reports duplicate rows and invalid cells before writing. The archive is regenerated from the complete worksheet, so edited rows replace earlier values and deleted rows disappear. Reordering rows or reimporting the same content produces the same file. Items on the same date sort by title, type and venue.

### Update the archive

From the repository root, install the import dependency once in a Python virtual environment. The Astro build uses the generated Markdown and requires no Python setup.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r scripts/requirements-outputs.txt
```

Validate with `--dry-run`, then run the same command without it to write the archive.

```bash
python scripts/import_outputs.py "Items to be included in the GUARDIANS website.xlsx" --dry-run
python scripts/import_outputs.py "Items to be included in the GUARDIANS website.xlsx"
```

For a Google Sheet that can be downloaded without signing in, pass its regular sharing URL. The importer downloads the workbook as Excel. The `gid` in the URL does not select the tab, so use `--sheet` as needed. For a restricted Google Sheet, use **File → Download → Microsoft Excel (.xlsx)** and import the downloaded copy.

```bash
python scripts/import_outputs.py "https://docs.google.com/spreadsheets/d/SHEET_ID/edit" --sheet "Outputs"
```

Review `git diff -- src/content/outputs/archive.md` for updates and removals, run `pnpm build`, and preview `/about/outputs` with `pnpm dev`. Commit the generated archive and follow the [branch and release workflow](#branch-and-release-workflow). Keep the working spreadsheet in its agreed storage location.

## Activity Items

Activity items appear in the homepage Activity section. The homepage shows the three most recent items by `date`.

Use this for news posts, meetings, releases, and program outputs.

```md
---
title: Short activity title
summary: One sentence describing the activity and why it matters.
date: 2026-06-17
type: News
href: https://example.org/relevant-page
---
```

Required fields:

- `title`: short display title.
- `summary`: one concise sentence.
- `date`: use `YYYY-MM-DD`.
- `type`: one of `Meeting`, `News`, `Output`, `Release`.
- `href`: public URL or internal site path.

## Catalogue Items

Catalogue items appear on the Services & resources page.

Use this for services, software, data resources, infrastructure components, documentation, guidance, publications, and reports.

```md
---
title: Short catalogue item title
summary: One sentence describing what the item is.
userValue: One sentence explaining what this helps users do.
capabilities:
  - Data access and authorisation
outputType: Software / tool
status: Available
visibility: Public
leadOrganisations:
  - Australian BioCommons
contributingOrganisations:
  - National Computational Infrastructure
contributionTypes:
  - Technical delivery
  - Standards / interoperability
intendedUsers:
  - Researchers
  - Product owners and engineers
partnerContributions:
  - trust-and-identity
href: https://example.org/item
featured: false
---
```

Required fields:

- `title`: short display title.
- `summary`: what the item is.
- `userValue`: what the item helps users do.
- `capabilities`: one or more controlled capability values.
- `outputType`: one controlled output type.
- `status`: one controlled status.
- `visibility`: one controlled visibility/access value.
- `leadOrganisations`: one or more controlled organisation names.
- `contributionTypes`: one or more controlled contribution types.
- `partnerContributions`: one or more `projectSlug` values from existing files in `src/content/partner-contributions/`.

Optional fields:

- `contributingOrganisations`: controlled organisation names.
- `intendedUsers`: controlled intended user values.
- `href`: public URL, internal path, or `mailto:` link.
- `featured`: `true` or `false`; featured items sort higher in catalogue results.

## Partner Contributions

Partner contribution cards appear on the Partners & contributions page.

Use this for project-level descriptions of partner work contributing to GUARDIANS capabilities.

```md
---
projectSlug: trust-and-identity
title: Partner project title
order: 10
leadOrganisations:
  - Australian Access Federation
deliveryUnits:
  - Bio21 Institute
collaboratingOrganisations:
  - Australian BioCommons
description: One sentence describing the partner contribution.
capabilityAreas:
  - Trusted researcher identity
  - Data access and authorisation
---
```

Required fields:

- `title`: project or contribution title.
- `projectSlug`: a unique kebab-case slug for this partner contribution entry.
- `order`: number controlling display order.
- `leadOrganisations`: one or more controlled organisation names.
- `description`: one concise sentence.
- `capabilityAreas`: one or more controlled capability values.

Optional fields:

- `deliveryUnits`: controlled delivery unit names.
- `collaboratingOrganisations`: controlled organisation names.

## Controlled Vocabulary

Values must match exactly, including capitalisation, punctuation, slashes, and apostrophes. The source of truth is `src/data/vocabularies.ts`.

Partner contribution slugs are defined by the `projectSlug` values present in `src/content/partner-contributions/`. The build will fail if a catalogue entry references a slug that does not exist, or if two partner contribution entries reuse the same slug.

### Capability Values

- `Data discovery`
- `Data commons and repositories`
- `Scalable analysis environments`
- `Trusted researcher identity`
- `Data access and authorisation`
- `Governance, policy and operations`

### Output Types

- `Service`
- `Software / tool`
- `Data resource`
- `Infrastructure component`
- `Documentation / guidance`
- `Publication / report`

### Status Values

- `Available`
- `Pilot`
- `In development`

### Visibility / Access Values

- `Public`
- `Controlled access`
- `Internal`

### Contribution Types

- `Technical delivery`
- `Infrastructure operations`
- `Data stewardship`
- `Governance / expertise`
- `Standards / interoperability`
- `Training / capability building`
- `Community engagement`
- `Program coordination`

### Organisations

- `Australian BioCommons`
- `Australian Access Federation`
- `Bioplatforms Australia`
- `Centre for Population Genomics`
- `Children's Cancer Institute / Zero Childhood Cancer`
- `Garvan Institute of Medical Research`
- `Murdoch Children's Research Institute`
- `National Collaborative Research Infrastructure Strategy`
- `National Computational Infrastructure`
- `QIMR Berghofer Medical Research Institute`
- `University of Melbourne`
- `University of Sydney`

### Delivery Units

- `Bio21 Institute`
- `Collaborative Centre for Genomic Cancer Medicine`
- `Melbourne School of Psychological Sciences`

### Intended Users

- `Clinician researchers`
- `Data owners`
- `Data stewards and custodians`
- `Funders and media`
- `Funding agencies`
- `Infrastructure operators`
- `Infrastructure providers`
- `Partners`
- `Product owners and engineers`
- `Researchers`
- `Software developers`

## Writing Guidelines

- Keep titles short and specific.
- Use Australian English.
- Prefer one clear sentence for summaries and descriptions.
- Start `userValue` with a verb such as `Helps`, `Enables`, `Supports`, or `Provides`.
- Avoid internal acronyms unless they are already familiar to the intended audience.
- Do not invent status, access, organisation, or capability labels.
- If a required value is unknown, leave a note for the maintainer rather than guessing.

## Validation

Technical contributors should run:

```bash
pnpm build
```

The build validates content against the Astro schemas in `src/content.config.ts`. If a controlled vocabulary value is misspelled or missing, the build will fail and identify the field that needs fixing.
