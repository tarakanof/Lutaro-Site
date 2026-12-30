import type { APIRoute } from 'astro';
import { base } from '../lib/site.mjs';

// Every page in this folder, in the order people need them.
const ORDER = ['', 'setup/', 'compatibility/', 'format/', 'support/', 'privacy/'];
const found = Object.keys(import.meta.glob('./*.astro')).map((file) => file.replace(/^\.\/|\.astro$/g, '')).map((name) => (name === 'index' ? '' : `${name}/`));
const rank = (page: string) => (ORDER.includes(page) ? ORDER.indexOf(page) : ORDER.length);

export const GET: APIRoute = ({ site }) => {
  const urls = found
    .sort((a, b) => rank(a) - rank(b))
    .map((page) => `  <url><loc>${new URL(`${base}/${page}`, site).href}</loc></url>`);
  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml' } },
  );
};
