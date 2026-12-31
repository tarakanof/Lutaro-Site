import type { APIRoute } from 'astro';
import { getCollection, render } from 'astro:content';
import { CATEGORIES, inOrder } from '../../lib/help.mjs';
import { sectionsOf } from '../../lib/help-search.mjs';
import { base } from '../../lib/site.mjs';

// What the help search reads. It is fetched when someone first uses the search field.
export const GET: APIRoute = async () => {
  const pages = await Promise.all(
    inOrder(await getCollection('help')).map(async (entry) => {
      const { headings } = await render(entry);
      return {
        url: `${base}/help/${entry.id}/`,
        title: entry.data.title,
        description: entry.data.description,
        category: CATEGORIES.find((category) => category.id === entry.data.category)!.title,
        keywords: entry.data.keywords,
        sections: sectionsOf(entry.body ?? '', headings.filter((h) => h.depth === 2 || h.depth === 3).map((h) => h.slug)),
      };
    }),
  );
  return new Response(JSON.stringify(pages), { headers: { 'Content-Type': 'application/json' } });
};
