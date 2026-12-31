import { defineConfig } from 'astro/config';
import { remarkHelp } from './src/lib/help-markdown.mjs';

// Where the site lives. Canonical links, the sitemap, robots.txt, social tags
// and every internal link are derived from these two lines. The old address,
// tarakanof.github.io/Lutaro-Site/, only redirects (scripts/build-redirects.mjs).
const SITE = 'https://lutaro.akitaka.me';
const BASE = '/';

export default defineConfig({
  site: SITE,
  base: BASE,
  image: { service: { entrypoint: './src/lib/image-service.mjs' } },
  // The styles are small, and inlining them saves the first paint a round trip.
  build: { inlineStylesheets: 'always' },
  markdown: { remarkPlugins: [[remarkHelp, { base: BASE.replace(/\/$/, '') }]] },
});
