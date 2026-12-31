import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { inOrder } from '../lib/help.mjs';
import { base } from '../lib/site.mjs';

// Every page in this folder, in the order people need them, then the help pages.
const ORDER = ['', 'help/', 'setup/', 'compatibility/', 'format/', 'support/', 'privacy/'];
const found = Object.keys(import.meta.glob('./*.astro')).map((file) => file.replace(/^\.\/|\.astro$/g, '')).map((name) => (name === 'index' ? '' : `${name}/`)).filter((page) => page !== '404/');
const rank = (page: string) => (ORDER.includes(page) ? ORDER.indexOf(page) : ORDER.length);

export const GET: APIRoute = async ({ site }) => {
  const line = (page: string, day = '') => `  <url><loc>${new URL(`${base}/${page}`, site).href}</loc>${day && `<lastmod>${day}</lastmod>`}</url>`;
  const urls = [
    ...[...found, 'help/'].sort((a, b) => rank(a) - rank(b)).map((page) => line(page)),
    ...inOrder(await getCollection('help')).map((entry) => line(`help/${entry.id}/`, entry.data.checked.toISOString().slice(0, 10))),
  ];
  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml' } },
  );
};
