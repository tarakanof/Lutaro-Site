# Lutaro

Public site and support hub for **Lutaro** - a native iPhone, iPad and Mac app
for managing Sony camera **Picture Profiles** and **Creative Looks**. Build a
reusable library of looks, organize them with tags, and write them to your
camera's slots over Wi-Fi, or over USB from iPhone and iPad.

## Links

- **App Store:** https://apps.apple.com/app/lutaro/id6799778506
- **Help, with search:** https://lutaro.akitaka.me/help/
- **Camera setup guide:** https://lutaro.akitaka.me/setup/
- **Create a profile file:** https://lutaro.akitaka.me/format/
- **Camera compatibility:** https://lutaro.akitaka.me/compatibility/
- **Privacy policy:** https://lutaro.akitaka.me/privacy/
- **Support:** https://lutaro.akitaka.me/support/ - email
  <lutaro@akitaka.me>, or [open an issue](https://github.com/tarakanof/Lutaro-Site/issues)
  (bug reports, questions, and feature requests welcome)

## Privacy in one line

Lutaro collects no data: no accounts, no analytics, no tracking, no servers.
Your profile library stays on your device (or in your own iCloud). See the
[full policy](https://lutaro.akitaka.me/privacy/).

## Disclaimer

Lutaro is an independent product - not made, owned, endorsed, or supported by
Sony. "Sony" and "α" are trademarks of their respective owners. Support for
Lutaro is provided by the developer (<lutaro@akitaka.me>), not by Sony.

---

This repository hosts the static site served at
https://lutaro.akitaka.me/ on Cloudflare. The app itself is
developed in a separate private repository.

The site is built with [Astro](https://astro.build): pages live in
`src/pages/`, the shared layout in `src/layouts/Base.astro`. Local dev:
`npm install && npm run dev`.

Pushing to `main` does two things. Cloudflare builds the site and serves `dist/`
as set in `wrangler.jsonc`. `.github/workflows/deploy.yml` runs the checks and
publishes a small redirect for every page to the old address,
`tarakanof.github.io/Lutaro-Site/`. Released versions of the app open `/setup/`
and `/privacy/` there, so keep the redirects running.

The address is set once, in `SITE` and `BASE` at the top of
`astro.config.mjs`. Links, canonical and social tags, the sitemap and
`robots.txt` all follow from those two lines. The app links to `/setup/` and
`/privacy/`, so those two paths must not change.

`npm run check` is the pre-merge gate: unit tests (`npm test`), `astro build`,
then an internal-link check over `dist/`. The `/compatibility/` page is
generated at build time from the vendored catalog export in `src/data/` - see
[`src/data/README.md`](src/data/README.md) for what is generated and how to
refresh it. The build fails rather than publishing a camera claim it cannot
validate.

## Help section

Each file in `src/content/help/` is one page under `/help/`. Its
[README](src/content/help/README.md) has the writing rules and the fields at the
top of a page. The help home, the sitemap and the search index are made from
those files, so a new page needs nothing else.

Search runs in the browser with no service behind it. `src/lib/help-search.mjs`
does the matching, and `/help/search.json` is its index. When people use a word
the pages don't, add it to the page's `keywords`, or to the synonyms in that
file if it holds everywhere. `src/lib/help-search.test.mjs` checks that real
questions find the right page.

## Art and design

[`docs/design-guide.md`](docs/design-guide.md) has everything about how the site looks: colors, type, the objects and
the light on them, movement, app pictures, words, and how to add a section or a picture. It also says how to render
the art again, where every asset comes from and which ones are not in this repository.

The objects are Blender scenes in `blender/`, the finished pictures are in `src/assets/`. Building the site needs
neither Blender nor anything from outside this repository. A first build is slow, because it makes all picture sizes.

The device frames in the finished pictures are Apple's, used under the Apple
Design Resources License. They may be used only in pictures of app screens for
Apple platforms, and no license for this repository extends to them.

## Copyright

All rights reserved. The design, pictures and texts may not be reused.
Material from others, such as the sample photos and Apple's device frames, keeps
its own terms: see the [asset list](docs/design-guide.md#assets).
