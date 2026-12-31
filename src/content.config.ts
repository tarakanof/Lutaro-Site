import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';
import { CATEGORY_IDS, PLATFORM_IDS } from './lib/help.mjs';

// One Markdown file is one help page: src/content/help/<slug>.md is /help/<slug>/.
// The rules for writing one are in src/content/help/README.md.
const help = defineCollection({
  loader: glob({ pattern: ['*.md', '!README.md'], base: './src/content/help' }),
  schema: z.object({
    /** The heading, and the words people search for. */
    title: z.string().max(70),
    /** The line under a search result, here and on Google. */
    description: z.string().min(50).max(165),
    category: z.enum(CATEGORY_IDS as [string, ...string[]]),
    /** Place inside its category. */
    order: z.number(),
    platforms: z.array(z.enum(PLATFORM_IDS as [string, ...string[]])).min(1),
    /** Needs Lutaro Pro. */
    pro: z.boolean().default(false),
    /** Other words people type for this. Only the search reads them. */
    keywords: z.array(z.string()).default([]),
    /** Slugs of the pages to read next. */
    related: z.array(z.string()).max(5).default([]),
    /** Shown first on /help/, under "Asked most". */
    top: z.boolean().default(false),
    /** The day the facts were last checked. */
    checked: z.coerce.date(),
  }),
});

export const collections = { help };
