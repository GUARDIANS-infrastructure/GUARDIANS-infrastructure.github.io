import { defineCollection, z } from "astro:content";
import {
  capabilityValues,
  contributionTypes,
  deliveryUnitValues,
  intendedUserValues,
  organisationNames,
  outputTypes,
  statusValues,
  visibilityValues,
} from "./data/vocabularies";

const catalogue = defineCollection({
  type: "content",
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    userValue: z.string(),
    capabilities: z.array(z.enum(capabilityValues)).min(1),
    outputType: z.enum(outputTypes),
    status: z.enum(statusValues),
    visibility: z.enum(visibilityValues),
    leadOrganisations: z.array(z.enum(organisationNames)),
    contributingOrganisations: z.array(z.enum(organisationNames)).default([]),
    contributionTypes: z.array(z.enum(contributionTypes)),
    intendedUsers: z.array(z.enum(intendedUserValues)).default([]),
    partnerContributions: z
      .array(z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/))
      .default([]),
    href: z.string().optional(),
    featured: z.boolean().default(false),
  }),
});

const activity = defineCollection({
  type: "content",
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    date: z.date(),
    type: z.enum(["Meeting", "News", "Output", "Release"]),
    href: z.string(),
  }),
});

const outputs = defineCollection({
  type: "content",
  schema: z.object({
    outputs: z.array(
      z.object({
        date: z.string().date(),
        title: z.string().min(1),
        type: z.string().min(1),
        venue: z.string().optional(),
        location: z.string().optional(),
        contributors: z.string().optional(),
        href: z
          .string()
          .url()
          .regex(/^https?:\/\//i)
          .optional(),
      }),
    ),
  }),
});

const partnerContributions = defineCollection({
  type: "content",
  schema: z.object({
    projectSlug: z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/),
    title: z.string(),
    order: z.number(),
    leadOrganisations: z.array(z.enum(organisationNames)),
    deliveryUnits: z.array(z.enum(deliveryUnitValues)).default([]),
    collaboratingOrganisations: z.array(z.enum(organisationNames)).default([]),
    description: z.string(),
    capabilityAreas: z.array(z.enum(capabilityValues)),
  }),
});

export const collections = {
  activity,
  catalogue,
  outputs,
  "partner-contributions": partnerContributions,
};
