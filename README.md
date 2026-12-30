# Lutaro

Public site and support hub for **Lutaro** - a native iPhone and iPad app
for managing Sony camera **Picture Profiles** and **Creative Looks**. Build a
reusable library of looks, organize them with tags, and write them to your
camera's slots over Wi-Fi or USB.

## Links

- **App Store:** https://apps.apple.com/app/lutaro/id6799778506
- **Camera setup guide:** https://tarakanof.github.io/Lutaro-Site/setup/
- **Create a profile file:** https://tarakanof.github.io/Lutaro-Site/format/
- **Camera compatibility:** https://tarakanof.github.io/Lutaro-Site/compatibility/
- **Privacy policy:** https://tarakanof.github.io/Lutaro-Site/privacy/
- **Support:** https://tarakanof.github.io/Lutaro-Site/support/ - email
  <lutaro@akitaka.me>, or [open an issue](https://github.com/tarakanof/Lutaro-Site/issues)
  (bug reports, questions, and feature requests welcome)

## Privacy in one line

Lutaro collects no data: no accounts, no analytics, no tracking, no servers.
Your profile library stays on your device (or in your own iCloud). See the
[full policy](https://tarakanof.github.io/Lutaro-Site/privacy/).

## Disclaimer

Lutaro is an independent product - not made, owned, endorsed, or supported by
Sony. "Sony" and "α" are trademarks of their respective owners. Support for
Lutaro is provided by the developer (<lutaro@akitaka.me>), not by Sony.

---

This repository hosts the static site served at
https://tarakanof.github.io/Lutaro-Site/ via GitHub Pages. The app itself is
developed in a separate private repository.

The site is built with [Astro](https://astro.build): pages live in
`src/pages/`, the shared layout in `src/layouts/Base.astro`. Pushing to
`main` builds and deploys via `.github/workflows/deploy.yml`. Local dev:
`npm install && npm run dev`.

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

## Home page art

The objects on the home page are Blender scenes in `blender/`. The masters they
produce are in `src/assets/home/`; Astro makes the AVIF and WebP sizes from
them at build time.

- `kit.py` has the shared materials, slides and lights, `toaster.py` the red
  camera. The other scripts are one scene each.
- `flight.py` says where every slide of the hero is while the page scrolls, from
  0 at the top to 1. `hero.py` renders any moment of it, for example
  `python blender/hero.py test.png 1536 1104 32 desktop 0.5`.
- `alternative/` has the scenes for the other art direction, which is kept in
  `prototypes/a/`.

To render again you need Python with Blender 5 as the `bpy` module, and Python
with Pillow, numpy and pillow-avif-plugin for the image steps. `<kit>` is a folder
that is not in this repository: the sample photos, app captures, app icon and
Apple's device frames.

```sh
python blender/textures.py <kit>/photos blender/tex   # slide photos and labels
blender/render_all.sh <python with bpy> <out>         # every scene, or name some: hero-base tray
python blender/build_images.py <out> <kit>            # masters, icons, social image
python blender/flight_pack.py <out>                   # what the hero needs to move
```

The hero is a still picture first: `hero.webp` is the whole scene at the top of
the page. After the first paint `src/scripts/hero.ts` puts a canvas over the part
where things move, and `src/scripts/flight.ts` draws it with WebGL 2 for the
current scroll position. Under reduced motion, without scripts or without WebGL 2
the still stays.

The canvas lights the slides the way the scene does. `flight_bake.py` takes what
it needs from Blender: the camera, the poses, the light on every slide, and the
floor, the camera's top and the box without direct sun. The shader looks from each
point towards the sun, sees which slides are in the way, and mixes the picture with
sun (`hero-base`) and the one without. So a shadow is where Blender puts it, also
on other slides. `flight_pack.py` writes all of it to `src/assets/home/flight/`;
do not edit those files by hand. After a change in `flight.py`, render `hero`,
`hero-m`, `flight-desktop` and `flight-mobile` again, then run `build_images.py`
and `flight_pack.py`. After a change to the scene itself, render every `hero-*`
too. A slide needs a clear path, because two that touch cut into each other on
screen.

The home page has no dark version (`color-scheme: only light`). Don't put a CSS
background behind an app capture to make it larger: extend the picture instead, in
`build_images.py`. Extensions that darken pages change the color but not the picture.

To try a change, run one scene small and with few samples, for example
`python blender/hero.py test.png 850 610 32`. If you move the slide in
`bank.py` or the toast in `toast.py`, `build_images.py` prints the new overlay
position for the styles in `src/pages/index.astro`.
