import type { APIRoute } from 'astro';
import { base } from '../lib/site.mjs';

// Crawlers only read robots.txt at the root of a host. Under github.io/<repo>/
// this file is ignored; on a custom domain it starts to count.
export const GET: APIRoute = ({ site }) =>
  new Response(`User-agent: *\nAllow: /\n\nSitemap: ${new URL(`${base}/sitemap.xml`, site).href}\n`, {
    headers: { 'Content-Type': 'text/plain' },
  });
