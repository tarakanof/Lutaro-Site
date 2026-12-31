#!/usr/bin/env node
/**
 * Writes one small page per built page into `redirects/`, for the site's old
 * address on GitHub Pages. GitHub Pages cannot send a real redirect, so each
 * page sends the browser on itself. The app opens /setup/ and /privacy/ there.
 */
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { glob } from 'node:fs/promises';
import path from 'node:path';

const OUT = 'redirects';
const { site } = (await import('../astro.config.mjs')).default;
const OLD_BASE = '/Lutaro-Site';

const page = (target, script) => `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Lutaro has moved</title>
<link rel="canonical" href="${target}">
<script>${script}</script>
<meta http-equiv="refresh" content="0; url=${target}">
<p>This page has moved to <a href="${target}">${target}</a>.</p>
</html>
`;

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT);
let count = 0;
for await (const file of glob('**/index.html', { cwd: 'dist' })) {
  const target = new URL(file.replace(/index\.html$/, ''), `${site}/`).href;
  mkdirSync(path.join(OUT, path.dirname(file)), { recursive: true });
  // The script keeps #sections and searches, which the plain refresh would drop.
  writeFileSync(path.join(OUT, file), page(target, `location.replace(${JSON.stringify(target)} + location.search + location.hash)`));
  count += 1;
}
// Any other old address goes to the same path on the new one.
writeFileSync(
  path.join(OUT, '404.html'),
  page(`${site}/`, `location.replace(${JSON.stringify(site)} + location.pathname.replace(/^${OLD_BASE.replace('/', '\\/')}/, '') + location.search + location.hash)`),
);
console.log(`build-redirects: ${count} pages point to ${site}`);
