import type { APIRoute } from 'astro';
import { base } from '../lib/site.mjs';

export const GET: APIRoute = ({ site }) =>
  new Response(`User-agent: *\nAllow: /\n\nSitemap: ${new URL(`${base}/sitemap.xml`, site).href}\n`, {
    headers: { 'Content-Type': 'text/plain' },
  });
