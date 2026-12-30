import { defineConfig } from 'astro/config';

// Where the site lives. A move to a custom domain is these two lines:
// SITE becomes the domain and BASE becomes '/'. Canonical links, the sitemap,
// robots.txt, social tags and every internal link are derived from them, and
// the page paths (/setup/, /privacy/, ...) stay the same.
const SITE = 'https://tarakanof.github.io';
const BASE = '/Lutaro-Site';

export default defineConfig({
  site: SITE,
  base: BASE,
  // The styles are small, and inlining them saves the first paint a round trip.
  build: { inlineStylesheets: 'always' },
});
