# Design guide

For anybody who wants to add a section, an object or a help picture that belongs to the family, or to render an existing one again. You need this repository and the private asset folder, laid out as `kit/` and `tex/` ([Assets](#assets) says what is in it).

- [The idea](#the-idea)
- [Colors](#colors) · [Type](#type) · [The camera](#the-camera) · [Objects](#objects) · [Light and shadow](#light-and-shadow) · [Background drawings](#background-drawings)
- [Movement](#movement) · [App pictures](#app-pictures) · [Weights and sizes](#weights-and-sizes) · [Words](#words)
- [Phones](#phones) · [Dark mode](#dark-mode) · [Accessibility](#accessibility)
- Recipes: [set up](#set-up) · [render everything again](#render-everything-again-from-nothing) · [add a section](#add-a-section) · [add an object](#add-an-object) · [add a help picture](#add-a-help-picture)
- [Checks](#checks-before-a-change-is-done) · [Decisions](#decisions) · [Assets](#assets)

## The idea

![The home page from top to bottom, cut into five columns](design-guide/page-home.webp)

- **A look is a slide.** Every saved look is a mounted 35 mm slide with a photo, a stamped name and a bit of dirt.
- **The camera is a toaster.** It has a handful of numbered slots and a lever, and slides go in like bread. Lutaro keeps all the slides that don't fit.
- **One section, one color.** The color fills the window from edge to edge and meets the next one in a slanted edge.
- **One section, one object, one joke.** The object explains the feature before the words do. The joke is dry and short. A section with two objects has one too many.
- **Toy shop, seriously lit.** Few, solid, slightly worn things with real shadows. Nothing glows, floats or shines without a reason.

Help and the other reading pages belong to the same family, with less noise: a band of color, one object in it, then plain text on white or near black.

![The top of the help home and the camera list in light mode, of the profile format page and support in dark mode](design-guide/page-reading.webp)

## Colors

### Home page

![Fifteen swatches, one for each section, with their values](design-guide/colors-home.svg)

`bg` is the section, `head` its headline, `ink` its text, `line` the background drawing. They are the variables `--bg`, `--head`, `--ink` and `--ghost` at the top of each section's styles in `src/pages/index.astro`.

| Section | Text on background | Headline on background | Text over the drawing | Drawing on background |
|---|---|---|---|---|
| hero | 5.0 | 5.0 | | |
| library | 5.6 | 7.3 | 4.7 | 1.18 |
| slot | 7.7 | 4.9 | 7.0 | 1.10 |
| editor | 7.6 | 6.8 | 6.3 | 1.20 |
| read | 6.4 | 4.8 | 5.9 | 1.09 |
| share | 7.0 | 8.1 | 6.3 | 1.11 |
| pro | 11.7 | 9.7 | 10.2 | 1.14 |
| mac | 6.0 | 6.6 | 5.2 | 1.15 |
| devices | 7.1 | 13.2 | 6.4 | 1.11 |
| duo | 11.0 | 10.2 | 9.5 | 1.15 |
| connect | 6.2 | 6.2 | | |
| cameras | 7.7 | 9.8 | 6.8 | 1.13 |
| things | 11.3 | 6.4 | 9.9 | 1.14 |
| faq | 9.5 | 6.7 | 8.3 | 1.15 |
| last | 4.7 | 4.7 | | |
| footer | 9.7 | | | |

Rules:

- Text has at least 4.5 : 1 on its background, also where a drawing runs behind it. A headline may go down to 3 : 1 over a drawing, because it is large.
- Text and headline are a very dark or very light shade of the background's own hue. On the dark sections the headline takes a second color.
- A drawing has 1.09 to 1.20 : 1 on its background. Less disappears, more competes with the text.
- **Neighbors** differ by at least 3 : 1 in lightness or by at least 100° in hue. If neither holds, change the order. All present pairs pass: the closest are read and share (1.1 : 1, 138°) and hero and library (1.5 : 1, 143°).
- Red opens the page and closes it. No other section is red.
- `connect` and `last` have a slight gradient from top to bottom, only to meet the color of their render. No other gradients.

### Reading pages

![Five swatches for the bands of the other pages](design-guide/colors-pages.svg)

The band's color is the page's `tone` (`src/layouts/Base.astro`, `src/layouts/Reading.astro`).

| Tone | Pages | Text on band | Accent, light | Accent, dark |
|---|---|---|---|---|
| turquoise | help, setup | 5.5 | `#08756e` (5.6) | `#45d3c8` (9.9) |
| cobalt | profile format | 7.3 | `#1746d6` (7.3) | `#93b1ff` (8.7) |
| lime | cameras, page not found | 9.8 | `#556300` (6.6) | `#cfe53a` (12.9) |
| lilac | privacy | 9.9 | `#5a3fb0` (7.6) | `#d0c2ff` (11.1) |
| amber | support | 7.2 | `#8a4b00` (6.8) | `#f6b02c` (9.7) |

| Use | Light | Dark |
|---|---|---|
| page, `--bg` | `#fff` | `#14151b` |
| text, `--text` | `#1d1d1f` (16.8) | `#f2f2f4` (16.3) |
| second and third text | `#55555c` (7.4), `#66666c` (5.7) | `#b6b6bd` (9.0), `#a2a2a9` (7.2) |
| surface, border | `#f4f4f6`, `#dfdfe4` | `#1f2129`, `#363945` |
| drawing behind the page, `--quiet` | `#f1f3f6` | `#1a1c24` |
| link | `#0a55c8` (6.7) | `#86b6ff` (8.8) |
| warning | `#fff0c9` | `#3a2b09` |

### Slanted edges

- `--cut: clamp(1.625rem, 6vw, 5.75rem)` is how much an edge rises over the width of the window: 3.4° up to 1533 px, flatter on wider windows.
- Each section lies on top of the one before. `cut-up` rises to the right, `cut-down` falls to the right, and the two alternate. The first section has neither.
- The class does everything: it pulls the section up by `--cut`, cuts it with `clip-path` and adds the room back as padding.
- Reading pages have one edge below the band, `.8 × --cut` high, rising to the right.
- Only edges between colors are slanted. Text and framed devices stand straight. Captures without a frame may tilt, between 3° and 9°.

## Type

The system's own font, San Francisco on Apple devices: `-apple-system, BlinkMacSystemFont, "SF Pro Display", …` in `Base.astro`. No web fonts.

| What | Size | Weight | Line height | Letter spacing |
|---|---|---|---|---|
| Home, h1 | `clamp(2.75rem, 5.5vw, 5.5rem)` | 800 | .98 | −.048em |
| Home, h2 | `clamp(2.75rem, 5.1vw, 4.875rem)` | 800 | .98 | −.048em |
| Home, lead (`.say`) | `clamp(1.375rem, 2.15vw, 1.9375rem)` | 300, 400 on bright colors | 1.26 | −.03em |
| Home, side note (`.aside`) | `clamp(1.0625rem, 1.35vw, 1.25rem)` | 600 | 1.36 | −.02em |
| Reading, h1 | `clamp(2.25rem, 4.2vw, 3.375rem)` | 800 | 1 | −.045em |
| Reading, h2 / h3 | 1.75rem / 1.1875rem | 750 / 700 | | |
| Reading, text | 1.125rem | 400 | 1.55 | |

- **Line length.** Leads are 20 to 27em wide at most. Reading pages have a column of 35rem, 62 to 68 characters. The help home is 70rem wide, cameras and support 54rem.
- **Space.** The sides are `--gut: clamp(1.25rem, 5.5vw, 5rem)`, the content at most 80rem wide. Above and below a section's content there are `clamp(4rem, 6.4vw, 6.5rem)` plus the cut.
- **Large windows.** Above 1920 px the home page's root size grows with the window (`100vw / 120`), so type and art keep their proportions. For that reason lengths on the home page are in rem or vw.
- **Long keys in tables** may break after an underscore: `<wbr>`, which leaves the copied key in one piece. Nothing touches the next cell.
- Headlines end where the thought ends: `text-wrap: balance`, and `<br class="s">` for a break that only phones get.

## The camera

![The red camera with slides in three slots](design-guide/camera.webp)

There is **one camera**, built by `blender/toaster.py`. It is invented and carries no brand. A scene chooses its paint, which slots glow, the lever and the slides. It never changes the shape.

| Paint | Enamel | Under the wear | Leather | Used for |
|---|---|---|---|---|
| `RED_LOOK` | `C42410` | `B98A5A` | `5E0F0A` | the default: hero, connect, last call, help |
| `AMBER` | `CE8400` | `8A5A1C` | `6B3206` | slot section, topic "camera", camera list |
| `PLUM` | `DCC9A4` | `9A7F58` | `6E1A46` | Pro section, topic "pro", camera list |

What never changes:

- Body 26 × 9.4 units (1 unit is 10 mm), with its round ends.
- Four slots on top at x = ±2.95 and ±8.85, with steel rims and heating wires on both sides of the slide.
- The numbers 1 to 4 on the front band above the lens: DIN Alternate Bold, 2.5 high, cream `ECEAE3`.
- **Two** screws in the bottom plate in front, two at the back, at x = ±9.9.
- A plain top: slots and one steel shutter button. No flash shoe, no lamps, no second dial.
- The lens left of the middle with 40 marks, the dial right of it with 13 marks in the spectrum `E94B4B F5A623 F4D03F 39C26F 2C8DEF 9755E5`.
- The black lever on the right side. It travels 4.4 units.
- No strap lugs, no cord, no logo, no word on the body.

`toaster(T, lever=0, hot=(2,3), look=RED_LOOK, size=1, tall=0)`:

- `hot` lists the slots that glow, counted from 0. Only a slot that has just been written, or is about to be, glows.
- `size` is the scale of `T`. Pass both, or the paint of a small camera looks worn in giant flakes.
- `tall` stretches the leather. Only the upright back view for phones uses it.

A slide is `slide(name, …)` or, in a slot, `inslot(T, index, name, up, tilt)`. It is 5 × 5 units with a 3:2 window, and warped a little, because card never stays flat. Slides in a camera get `glow=.32`, so that the photo stays readable in shade.

## Objects

Every object has one meaning. If a new idea needs a meaning that is already taken, use that object again. All commands are names for `blender/render_all.sh`, see [Render everything again](#render-everything-again-from-nothing). Colors are the `lin('…')` values in the script. Materials come from `kit.py`: `mat()` for paint and card, `wear()` for rubbed edges, `leather()`, `film_mat()` and `mount_mat()` for slides.

### Home page

| Object | Means | Where | Script, render names, packed by | Paints and materials |
|---|---|---|---|---|
| ![](design-guide/box.webp) Long slide box | the library | hero | `hero.py`: `hero`, `hero-*`, `hero-m*`, `flight-*`, `og`. `build_images.py`, `flight_pack.py` | worn white card `ECEAE3`, icon face `F3F1EB` with the app's α and spectrum |
| ![](design-guide/camera.webp) Red camera | the camera and its slots | hero, connect, last call, help | `toaster.py` | see [The camera](#the-camera) |
| ![](design-guide/slide.webp) Slide | one look | everywhere | `kit.slide()`, prints from `textures.py` and `mounts.py` | matte card, glossy film |
| ![](design-guide/tray.webp) Archive tray | room for more | library, page not found | `tray.py`: `tray`. `build_images.py` | worn blue `2A5BE8` over `9DB9F5`, wells `1238A8` |
| ![](design-guide/dropin.webp) Golden camera, from above | writing a look into a slot | slot | `dropin.py`: `dropin*`, `dropin-m*`. `build_images.py` | `AMBER` |
| ![](design-guide/light-table.webp) Light box with an iPhone beside it | what is already in there | read | `loupe.py`, `iphone.py`: `loupe`, `loupe-phone`, `loupe-m`, `loupe-m-phone`. `loupe_pack.py` | worn pink `D93A6C` over `F2C3CF`, black loupe |
| ![](design-guide/viewer.webp) Small home computer | previews: hold a look up to the light | share | `viewer.py`, `keyboard.py`: `viewer-*`, `viewer-m-*`. `viewer_pack.py` | worn ivory `E9DCC0` over `A98F66`, brown keys `41322A` and `7A6250`, red space bar |
| ![](design-guide/boxes.webp) Two boxes, TAKE ONE and THANKS | sharing: you give one and keep one | share | `share.py`: `share`, `share-m`. `build_images.py` | card, black embossed tape `17131A` |
| ![](design-guide/page-follow.webp) Camera from behind, with a scale and a dial | white balance follow | pro | `follow.py`, `iphone.py`: `follow-*`, `follow-m-*`. `follow_pack.py` | `PLUM`, glass tube, red bead |
| ![](design-guide/connect.webp) Cable, router, camera with a wire signal | three ways to connect | connect | `connect.py`: `connect`, `connect-m`. `build_images.py` | yellow braid and wire `F7B51E`, white shell `F1EFE8` |
| ![](design-guide/toast.webp) Toast with the α | the slots are for looks | last call | `toast.py`: `toast`, `toast-slice`. `build_images.py` | crust `8A4A17`, crumb `E9B566` |
| ![](design-guide/page-duo.webp) iPhone Duo, opening | both screens, one place in the app | duo | no Blender: `src/scripts/fold.ts` draws it, `src/scripts/duo.ts` plays it | our own model in motion, Apple's frame at rest |

The eight small things (`objects.py`: `objects`, cut up by `build_images.py`) stand on near black, 116 px wide, and need strong colors and a simple outline:

| | | | |
|---|---|---|---|
| ![](design-guide/thing-armchair.webp)<br>Armchair: no camera needed | ![](design-guide/thing-cloud.webp)<br>Cloud: iCloud sync | ![](design-guide/thing-magnifier.webp)<br>Magnifier: compare | ![](design-guide/thing-drawers.webp)<br>Drawers: your files |
| ![](design-guide/thing-paint.webp)<br>Six paint tins: color depth | ![](design-guide/thing-padlock.webp)<br>Padlock: no accounts | ![](design-guide/thing-card.webp)<br>Memory card 5: five photos | ![](design-guide/thing-letterbox.webp)<br>Letterbox: a person answers |

### Help and the other pages

One object for every help topic, named after the topic's id in `src/lib/help.mjs`. All from `help.py` (`help-<name>`), packed by `help_pack.py`. They have the same frame, so they stand on one line.

| | | | |
|---|---|---|---|
| ![](design-guide/topic-start.webp)<br>`start`: the first slide jumps out | ![](design-guide/topic-connect.webp)<br>`connect`: signal and phone | ![](design-guide/topic-fix.webp)<br>`fix`: shaken like a toaster | ![](design-guide/topic-camera.webp)<br>`camera`: a slide goes into slot 3 |
| ![](design-guide/topic-library.webp)<br>`library`: a box marked MINE | ![](design-guide/topic-pro.webp)<br>`pro`: the phone stays in the pocket | ![](design-guide/topic-more.webp)<br>`more`: locked box, sealed letter | |

| Object | Means | Where | Script, render name, packed by | Paints |
|---|---|---|---|---|
| ![](design-guide/patient.webp) Camera with thermometer and plaster | something is wrong | help home | `patient.py`: `patient`. `build_images.py` | `RED_LOOK`, plaster `EDB88D` |
| ![](design-guide/cameras.webp) Three cameras | which cameras work | cameras | `help.py`: `help-cameras`. `help_pack.py` | all three paints |
| ![](design-guide/letter.webp) The camera posts a letter | write to us | support | `help.py`: `help-letter`. `help_pack.py` | letterbox `1E48C8`, flag `F4573A` |
| ![](design-guide/typing.webp) The computer, typing a profile | the text format | profile format | `viewer.py`: `viewer-text`. `help_pack.py` | as above, amber letters `FFC46B` |

The colors the help objects share: coral `F4573A`, cobalt `1E48C8`, teal `12A79C`, yellow `F2B32B`. Each means nothing by itself.

### What an object needs

- A solid body with rounded edges of 0.1 to 0.8 units and visible thickness. No thin symbols, no icons cut out of a sheet.
- Honest materials: enamel, card, steel, leather, glass, cloth. Roughness .3 to .8, never perfect plastic: `rvar` for uneven gloss, `bump` for grain, `wear()` for objects shown large.
- Words on embossing tape or stamped, in Andale Mono or DIN, two words at most.
- An outline that can be recognized at 72 px. Look at it at that size before you go on.
- No Sony logo and no real camera, not even its outline. No logo on phones or computers.

## Light and shadow

One sun, one direction, on every page:

- **Sun** `sun('key', (.62, .8, -1.0), 3.1 to 4.2, .7 to 1.6, (1, .955, .89))`: from the front left and above, warm. Shadows fall to the **right and back**, about as long as the object is high. The angle of .7° to 1.6° keeps them crisp at the foot and slightly soft at the end.
- **Fill**: a large soft area light from the front left, a narrow strip from the front right for the highlight on enamel, a rim light from behind. `light()` in `help.py` has the values.
- **World**: a pale cold sky, strength .22 to .55.
- **Camera view**: from the front, slightly left, about 25° from above, with a long lens: `(-5, -92, 40)` looking at the middle of the object, 62 to 158 mm. The two scenes as wide as the window, hero and connect, have 42 to 48 mm. Long lenses keep the objects in one family. Wide lenses make toys look like buildings.
- **Seen from above** (tray, camera from behind): the sun is mirrored to `(.6, -.55, -1)` or `(.55, -.75, -.85)`, and the shadow falls to the right and toward the reader.

Two kinds of picture:

- **Opaque**, with its own floor (`sweep()`): hero, connect, last call. The page's color has to meet the picture's edge.
- **Transparent**, with a shadow catcher: everything else. Give the catcher the color of the page below it, because it tints the light that bounces up. Render with `view='Khronos PBR Neutral'`, or the paints drift away from the page's colors. The shadow of the golden camera is tinted brown by `build_images.py`.

How to tell that a thing **lies** on the table and does not stand:

1. It is seen from above, and its near edge is wider than its far edge.
2. It has a thin dark line where it touches the table, all around.
3. Its shadow is short, as long as the thing is thick, and falls in the same direction as every other shadow in the scene.
4. Its long shadow is missing. If the shadow is as long as the thing is high, it stands.

Two things on one table need the same height of the table, the same sun and the same camera. Render them in one scene. The iPhones beside the light box and the Pro camera are rendered that way, with the other object hidden but still throwing its shadow.

Never paint a shadow into a slide or a capture. CSS `box-shadow` is only for captures without a frame. The archive tray is the only render with a CSS shadow, because the whole section is its table.

## Background drawings

Large technical line drawings, one for a section, in a color close to the background. They are inline SVG in `src/components/Ghost.astro`: `<Ghost kind="iris" />`. Here they are drawn in the color of the text, so that you can see them.

| Drawing | Shows | Home section | Other pages | Size on a desktop |
|---|---|---|---|---|
| ![](design-guide/line-film.svg) `film` | film strip, frames 11 to 14 | library | cameras | 143.75rem, turned −13° |
| ![](design-guide/line-dial.svg) `dial` | shutter dial, 1 to 8 | slot | support | 44rem |
| ![](design-guide/line-gamma.svg) `gamma` | three gamma curves on a grid | editor | profile format | up to 78rem |
| ![](design-guide/line-iris.svg) `iris` | aperture with nine blades | read | help, privacy | up to 69rem |
| ![](design-guide/line-mounts.svg) `mounts` | sheet of slide mounts | share | behind the help home | 78rem, turned −8° |
| ![](design-guide/line-reel.svg) `reel` | slide carousel | pro | | 74rem |
| ![](design-guide/line-lens.svg) `lens` | lens in section, with its rays | mac | setup | 100rem |
| ![](design-guide/line-scope.svg) `scope` | vectorscope | devices | | 68rem |
| ![](design-guide/line-fold.svg) `fold` | the fan of a hinge | duo | | 100rem |
| ![](design-guide/line-scale.svg) `scale` | focus scale in meters | cameras | | 108vw, along the slanted edge |
| ![](design-guide/line-bellows.svg) `bellows` | view camera on its rail | things | behind support | 54rem; behind support 108rem, its rail on the footer |
| ![](design-guide/line-finder.svg) `finder` | viewfinder frame | faq | | the empty column |

- **Stroke** 7 units, class `fine` 3, round ends, in drawings of about 1000 units. Letters 800, 120 units.
- **No opacity.** The color is `--ghost`, 1.09 to 1.20 : 1 on the background. Opacity would show where lines cross.
- **Real things.** The gamma curves are computed, the iris closes as an iris does, the lens has a plausible section. Invented technology looks like decoration.
- **Placement.** Large, cut by the edge of the window or the section, and mostly in empty space. Text may run over it. An object may stand on it. It must never look like a frame around something.
- **Beside text.** A line crosses the text or stays well away from it. It never runs along the edge of a column.
- **At the bottom.** A drawing behind a page runs on to the footer. An empty strip under it looks like a mistake.
- **Choosing.** The drawing belongs to the subject of the page. A page shows each drawing once.
- Two pages have a second one behind the text (`behind` in `Reading.astro`) in `--quiet`. Only pages without tables get it.
- `hero`, `connect` and `last` have none: their render fills the section.
- `aria-hidden`, no pointer events, never animated.

## Movement

Something moves only if the movement is the explanation. No section fades in. There are six moving things:

| What | Where | Driven by | Timing |
|---|---|---|---|
| Slides fly from the box to the slots | hero | scroll, `src/scripts/hero.ts`, WebGL 2 | whole flight in .33 window widths of scroll, phones .86; follows with a lag of 45 ms |
| A slide drops into slot 2, the slot glows | slot | scroll timeline, CSS | 28 to 46 % of the section's way, phones 22 to 40 % |
| Dial, screen, bead, app: one after the other | pro | scroll timeline, CSS, held | held for 55svh, phones 40svh; dial `cubic-bezier(.5, 0, .3, 1)`, bead `cubic-bezier(.45, 0, .3, 1)` |
| Next slide in the computer | share | space bar, click, first time by itself | out .24s `(.5, 0, .9, .5)`, in .38s `(.25, 1.5, .5, 1)`, lamp .46s linear |
| iPhone Duo opens | duo | once when it is in view, then the button | opens in 3.3 s, folds 1.35 times as fast |
| Toast pops out of slot 4 | last call | scroll timeline, CSS | 38 to 52 %, 6 % too high at 70 % of the way, then back |

- **Cause first.** What the user does moves first, what the app does follows, and both are in view.
- **Easing.** Things people push start slowly and stop softly. Springs jump a little too far, once. Only light is linear.
- **Holding the page** while it scrolls is allowed for one section, `pro`, because cause and effect must be seen together. Never longer than 55svh, never in a window lower than 480 px, and the scrolling itself is never slowed down or taken over.
- **Reduced motion:** nothing moves. The page shows the finished state: the slide in the slot, the scale after the switch, the Duo open, the toast out. The Duo also stays still with Save-Data.
- **Without scripts, WebGL 2 or scroll timelines** the still stays, and it is a complete picture. The moving layer fades in over it when it is ready, in exactly the same place.
- **At rest nothing is drawn.** Canvases draw while something changes. The hero gives its context back when it is far away, the Duo six seconds after its last move.

Budget, on a phone (390 at 3x) and a laptop (1512 at 2x), both with the processor slowed down four times: frames of 16.7 ms in the middle, none over 32 ms, no task longer than 50 ms, layout shift 0. The hero draws at most 5.5 million pixels, the Duo 3.7 million. `node scripts/look.mjs <address>` measures the frames.

### How the hero moves

`hero.webp` is the whole scene at the top of the page. `blender/flight.py` says where every slide is for a progress from 0 to 1, and both Blender and the page use it. `flight_bake.py` takes from Blender what the page needs: the camera, the poses, the light on every slide, and the floor, the camera's top and the box without direct sun. The shader looks from each point toward the sun, finds the slides in the way and mixes the sunny picture (`hero-base`) with the other one. So shadows are where Blender puts them, also on other slides. `flight_pack.py` writes it all to `src/assets/home/flight/`. Don't edit those files.

- After a change in `flight.py`: render `hero hero-m flight-desktop flight-mobile`, then run `build_images.py` and `flight_pack.py`.
- After a change to the scene: render every `hero-*` too.
- A slide needs a clear path, because two that touch cut into each other on screen. `python blender/hero.py test.png 1536 1104 32 desktop 0.5` renders the middle of the flight.

### How the other layers fit

The packing scripts write where everything goes: `dropin.json`, `follow.json`, `light-table.json`, `viewer.json`, `viewer-keys.json`. The pages read those files, so a render can move without anybody touching the styles. The one exception is the toast: `build_images.py` prints its place, and `.stage .lip` in `src/pages/index.astro` has to follow.

The light on the Pro dial is a picture of its own. It stands still while the dial turns under it.

## App pictures

| Place | Capture (`kit/screens-next/`) | Shown in |
|---|---|---|
| library | `iphone-library-grid-light`, `crop-search-light` | no frame, tilted |
| editor | `iphone-editor-wb-dark`, `iphone-editor-color-light` | no frame, sliders tilted |
| read | `iphone-camera-starters-light` | our own iPhone, lying |
| share | `mac-quicklook-*-wide-light`, `iphone-quicklook-*-light`, `mount-*` | the glass of the computer, the slides |
| pro | `iphone-camera-companion-dark`, `iphone-camera-followed-dark`, `crop-companion-live-activity` | our own iPhone, lying |
| mac | `mac-editor-light`, `mac-camera-slots-light` | Apple's MacBook Pro 14, Silver; the table without a frame |
| devices | `ipad-library-light`, `iphone-editor-capegold-light` | Apple's iPad Pro 13, landscape, and iPhone 17 Pro, Silver |
| duo | `duo-closed-editor-light`, `duo-open-library-light` | Apple's iPhone Duo, Star White, at rest |
| topics `connect`, `pro` | `iphone-camera-slots-light`, `iphone-companion-lockscreen` | our own iPhone, standing |
| help articles | `kit/screens-help/` | no frame |

- **Real captures only.** Cut, never retouched. No drawn interface, not even a button.
- **Never Apple's wallpaper.** It is Apple's picture. The lock screen in the pocket has one of our sample photos (Tulip Velvet) behind the captured clock, put together by `mounts.py`. The lock screen card on the home page has black corners, and the Mac's desktop is a plain color.
- **Light mode**, apart from three things that work better dark: the white balance square, the lock screen card and the phone on the plum table.
- **Never larger than their pixels.** On a 2x screen a capture is at most half as wide as it is in pixels: the MacBook up to 1903 px, the iPad up to 1500 px. The parrot photo has 762 pixels and is never shown wider than that in pixels of the screen.
- Some captures show a simulated camera. Never say in a caption that they were read from a real one.
- Nothing behind a capture may be a CSS color that extends it. Browser extensions that darken pages change the color and leave the picture alone. Extend the picture in `build_images.py`.

| | Our own model (`iphone.py`, `fold.ts`) or no frame | Apple's frame |
|---|---|---|
| Tilt | yes | never |
| Move | yes | never |
| Cover, or cut by something on the page | yes | never; only the window's edge may cut it |
| Shadow, reflection, other color | yes | never |
| With something else than our app on it | no | never |

Our own phones have no logo, are built from published measurements and use nothing of Apple's files.

## Weights and sizes

| Page | Now | Limit |
|---|---|---|
| Home, phone, 390 at 3x | 1784 KB | 1796 KB |
| Home, laptop, 1512 at 2x | 3295 KB | no more than now |
| Help home, phone | 149 KB | 195 KB |
| Help article, phone | 34 KB, and 39 KB for the search index when the page is idle | 60 KB without the index |
| Cameras, profile format, support, setup, privacy, phone | 16 to 58 KB | 75 KB |

Everything counts, scrolled to the end, text as gzip, 1 KB = 1024 bytes. A new picture on the home page has to be paid for by a smaller one.

- **Masters** are WebP in `src/assets/`: renders lossy at quality 90 to 95, captures lossless. Astro makes all sizes at build time.
- **`Pic.astro`** writes AVIF with WebP as the fallback. `quality` is the AVIF's (60 for reading pages, 64 to 80 for the home page). WebP gets 16 more. Widths larger than the master are dropped.
- **Sizes.** `sizes` must match the styles. List widths for 1x, 2x and 3x of what is shown, and end with the master's width. Full-width art goes up to 5120, for a 2560 px window at 2x. Phones get their own crop with `mobile`, up to 1755.
- **`image-service.mjs`** spends more time on AVIF files up to 1400 px, so a first build is slow and later ones are not.
- Topic pictures are 720 × 630, the objects of the bands 1100 to 1300 wide, the small things 400 × 400.
- Only the first picture of a page is `eager`. The hero is also preloaded, with the same quality in both places, or the browser loads it twice.

## Words

- Short sentences, everyday words, "you". Say what it does, then stop.
- **The joke is about the object, and it is true.** The slots are numbered, so "Drop it in slot 2. Or 4, we don't mind." The toaster idea may be taken at its word. We never joke about the reader, their photos, Sony or anything that went wrong.
- One joke per section, in the headline or in the last sentence. If the headline has it, the text is plain.
- On reading pages the jokes are in the pictures. Headings, steps, warnings, privacy and prices are plain.
- Say what is tested and what is expected. One camera was tested, and the page says so in the largest letters it has.
- Apostrophes are curly in everything people read, and straight in code, keys, the AI prompt and example files.
- The camera list starts with the tested camera. Then come α, ZV, RX, FX and the rest (`byFamily` in `src/lib/camera-find.mjs`).
- Pictures get an `alt` that says what is to be seen, in one or two sentences. Decoration gets `alt=""`.

What we never write:

- "Elevate", "seamless", "unleash", "effortless", "powerful", "stunning", or three adjectives in a row
- "This, not that" slogans, rhetorical questions, exclamation marks
- em dashes, emoji, labels in capitals above a headline
- numbers that prove nothing, quotes nobody said, "coming soon"
- "every photo", "every camera", or a promise that depends on somebody else

Help pages have [their own writing rules](../src/content/help/README.md).

## Phones

`max-width: 700px` is a phone, up to 1000 px a tablet with one column. The reading pages also change at 1240 px, where the list of contents moves beside the text.

- **Own pictures.** Large scenes have a second, upright render (`-m`) with its own camera, with fewer and larger things. Never shrink the wide picture.
- Words first, then the object, full width or running off one side. Devices are larger than the screen and cut by its edge, so that the text in them can be read.
- h2 about 44 px, text 17 px or more, links and buttons at least 44 px high.
- Nothing scrolls sideways between 320 and 2560 px.
- On reading pages the object stands to the right of the first lines, 7rem wide, and the contents fold.
- A drawing shows a third of itself or it goes: `finder` is hidden up to 1000 px.

## Dark mode

- **The home page has none.** It is a set of painted sections, `color-scheme: only light`.
- All other pages follow the system. The band keeps its color, the page below turns `#14151b`, and the accent gets its lighter version.
- Transparent objects must work on white and on near black: check for pale edges and for the shadow. On near black the shadow almost disappears, which is fine. A light halo is not.
- The catcher under the topics is a neutral `D9DDE2`, because they stand on both.
- Use the variables of `Reading.astro`. A color written into a page is a bug in one of the two modes.

## Accessibility

- Contrast as in [Colors](#colors). A state is never shown by color alone.
- Every movement has a still for `prefers-reduced-motion`.
- The moving layers are one picture for a screen reader: `role="img"` with one label, and the parts have `alt=""`.
- What reacts to a click is a real `<button>` or link with a name, works with the keyboard and shows its focus. The computer's keyboard is one button, and it says the new look in a `role="status"`.
- Headings go down one level at a time. The object of a band is not the heading.
- Links inside text are underlined.

## Set up

Needed: a Mac with Apple silicon. The scenes use its GPU through Metal and the fonts Helvetica, DIN Alternate, DIN Condensed and Andale Mono, which come with macOS. Also Node 22 or newer, [uv](https://docs.astral.sh/uv/), and Chrome for the checks. Tested with Node 26.15, uv 0.13 and these versions:

| | Version |
|---|---|
| Python | 3.11 (Blender's module accepts no other) |
| `bpy` | 5.0.1 |
| `numpy` | 1.26.4 |
| `pillow` | 13.0.0 |

One environment does everything, scenes and pictures. From the root of the repository:

```sh
npm install
export KIT=<private asset folder>/kit      # quote it if the path has spaces
export ART=<an empty folder outside the repository>
uv venv --python 3.11 "$ART/env"
uv pip install --python "$ART/env/bin/python" bpy==5.0.1 numpy==1.26.4 pillow==13.0.0 --extra-index-url https://download.blender.org/pypi/
export PY="$ART/env/bin/python"

"$PY" blender/textures.py "$KIT/photos" blender/tex         # slides: film and mounts
"$PY" blender/mounts.py "$KIT/screens-next" blender/tex     # the app's own slides, and what is on phones and the computer
ls blender/tex | wc -l                                      # 68
```

`blender/tex` holds photos and captures from outside and is ignored by git. Keep it that way. `tex/` in the private folder is a copy of it.

Try one scene, small and with few samples. It takes a few seconds:

```sh
"$PY" blender/patient.py "$ART/try.png" 500 400 32
```

## Render everything again from nothing

1. Do [Set up](#set-up).
2. Render. All of it took 34 minutes on an Apple M4 Pro, one scene after another. Results go to `$ART/renders`. Name single renders to get only those, for example `blender/render_all.sh "$PY" "$ART/renders" tray help-fix`.

   ```sh
   blender/render_all.sh "$PY" "$ART/renders"
   ```

3. Pack. This writes the masters in `src/assets/`, the numbers next to them, and the icons and the social picture in `public/`.

   ```sh
   "$PY" blender/build_images.py "$ART/renders" "$KIT"               # add names to write only those: ipad ui-grid
   "$PY" blender/flight_pack.py  "$ART/renders"                      # the hero's movement
   "$PY" blender/follow_pack.py  "$ART/renders" "$KIT"               # the Pro section
   "$PY" blender/loupe_pack.py   "$ART/renders" "$KIT"               # light box and iPhone
   "$PY" blender/viewer_pack.py  "$ART/renders" "$KIT/screens-next"  # the computer
   "$PY" blender/help_pack.py    "$ART/renders"                      # topics and bands
   ```

4. Run `git diff --stat`. Most files are listed, because Blender's noise is never the same twice. That is normal, as long as you see no difference: in our test all sizes and positions were the same, and the pictures differed by less than 1 of 255 on average. In `flight/*.json` a few numbers change by 0.001. The small objects of the home page reflect their neighbors, so `objects.py` may change a highlight on one object when you change another. Commit only the pictures you meant to change, and put the others back with `git checkout`.
5. Build the site and make the small pictures of this guide again:

   ```sh
   npm run check
   "$PY" blender/guide_pack.py
   ```

   `page-home.webp`, `page-reading.webp`, `page-follow.webp` and `page-duo.webp` are captured in a browser by hand.

If the numbers and samples of a render have to change, change them in `blender/render_all.sh`. It is the only place that has them.

`blender/alternative/` has the scenes of another direction, kept with its page in `prototypes/a/`. The site does not use them.

## Add a section

1. **One sentence.** Write what the section says. If it needs "and", it is two sections or none.
2. **Object and joke.** Choose an object from the tables above, or make one with the next recipe.
3. **Place and color.** Pick a background that passes the neighbor rule in [Colors](#colors) on both sides. Then a headline and a text in the same hue, 4.5 : 1 or more, and a line color of 1.1 to 1.2 : 1.
4. **Markup** in `src/pages/index.astro`. Alternate `cut-up` and `cut-down`, and swap the class in every section after the new one:

   ```astro
   <section class="shelf cut-up">
     <Ghost kind="reel" />
     <div class="wrap">
       <h2>Four words, at most eight.</h2>
       <p class="say">What it does, in one or two sentences.</p>
       <Pic src={shelf} quality={72} widths={[700, 1000, 1400, 2000, shelf.width]} sizes={`(max-width: 700px) 89vw, ${upTo(60, 1000)}`} class="object" alt="What is to be seen." />
     </div>
   </section>
   ```

5. **Styles**, next to those of its neighbors:

   ```css
   .shelf { --bg: #…; --ink: #…; --head: #…; --ghost: #…; }
   .shelf :global(.ghost) { width: 60rem; right: -20rem; top: 4rem; }
   ```

   A picture or drawing is in another component, so its class needs `:global()`.
6. **Phone.** Give it its place at 390 px. A wide scene gets its own upright render.
7. **Background drawing.** Use each only once on the page. A new one is a new `kind` in `Ghost.astro`. Add it to `HOME` in `blender/guide_pack.py` too, in the order of the page.
8. **Weight.** Measure, and save elsewhere what the section costs beyond the limit.
9. Do the [checks](#checks-before-a-change-is-done), then update the tables in this guide and run `blender/guide_pack.py`.

## Add an object

1. Start from this script. It renders a film can and its lid, with the light, the table and the view of the family. Save it as `blender/can.py`:

   ```python
   """A film can with a slide in it.
   usage: python can.py out.png W H samples      (transparent, with its own shadow)"""
   import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
   from kit import *
   out,W,H,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
   s=reset(); world((.95,.98,1,1),.44)
   T=empty('T',(0,0,0),(0,0,math.radians(14)))
   # ---- the object: 1 unit is 10 mm, z is up, y goes away from the viewer
   shell=wear(mat('shell',lin('1E48C8'),rough=.34,coat=.45,rvar=.06),lin('9DB9F5'),.3,.4)
   lid=mat('lid',lin('F4573A'),rough=.34,coat=.45,rvar=.06)
   lathe('can',[(0,0),(3.0,0),(3.2,.2),(3.2,5.4),(3.05,5.5),(2.95,5.4),(2.95,.3),(0,.3)],shell,T)
   lathe('lid',[(0,0),(3.3,0),(3.4,.1),(3.4,.9),(3.25,1.05),(0,1.05)],lid,T,(7.6,-2.2,0))
   slide('october',T,(0,.2,5.6),(math.radians(80),math.radians(-9),0),glow=.32,trans=.1)
   # ---- light, table, camera: the same for the whole family
   sun('key',(.62,.8,-1.0),3.5,1.4,(1,.955,.89)); area('soft',(-46,-50,46),(-4,0,8),40,9500,(1,.98,.96)); area('strip',(26,-52,30),(8,0,8),9,7000,(1,1,1),size_y=44); area('kick',(34,36,34),(5,0,12),16,8000,(.95,1,1))
   g=plate('table',[rrect(900,900,1)],.1,.01,mat('table',lin('D9DDE2'),rough=.9,spec=.1),None,1,(0,0,-.06)); g.is_shadow_catcher=True      # the color of the page below it
   camera((-5,-92,40),(3.4,0,3.4),142)
   render(out,W,H,SPP,view='Khronos PBR Neutral',transparent=True)
   ```

2. Render it small until the outline is right, then look at it at 72 px:

   ```sh
   "$PY" blender/can.py "$ART/can.png" 640 560 32
   ```

3. Building blocks in `kit.py`: `box` (rounded box), `plate` (a flat outline with holes, given thickness), `lathe` (anything turned), `tube` (wire and cable), `text`, `glyph` (the app's α), `slide`. `toaster(T)` adds the camera, after `from toaster import *`.
4. Check the shadow with [Light and shadow](#light-and-shadow): direction, length, contact. A pale gray haze far from the object is normal: it comes from the large soft light, and the packing scripts take it out.
5. Add a name with its final size and samples to `blender/render_all.sh`, in the list and in the `case`. Render about 1.5 times as large as the page shows it at 2x. 96 samples do for opaque scenes, 128 for small transparent ones.
6. Pack it. For a picture on the home page add a line to `build_images.py`, for a reading page to `help_pack.py`. Both let the shadow end softly before the picture does.
7. Show it with `Pic.astro`, enter it in the tables above and in `OBJECTS` in `blender/guide_pack.py`.

## Add a help picture

A help topic gets one object. Articles have no art of their own, only captures where the reader has to find something on the screen.

1. Find the picture for the topic: the camera, or what a photographer has on the table, doing one thing.
2. Add the topic to `CATEGORIES` in `src/lib/help.mjs`, for example with the id `travel`.
3. Add a scene with the same name to `blender/help.py`, before the last lines. Light, table and size come from there:

   ```python
   if what=='travel':                                         # the camera takes its slides along
       T=empty('T',(-4,0,0),(0,0,r_(14))); toaster(T,hot=()); film('northern',T,(SX[1],.52,TOP+1.9),(math.pi/2,r_(-1.5),0),1.06)
       B=empty('box',(12.5,-4,0),(0,0,r_(-22))); crate(TEAL,'0C7A72',(6.0,4.2,3.7),B)
       for i,k in enumerate(('october','cape-gold','meadow')): film(k,B,(0,-1.1+i*1.0,2.9),(math.pi/2-r_(13),0,r_(1.4*math.sin(i*4))))
       view((-5,-92,40),(2.4,0,8.6),84)
   ```

4. Try it, then render it in full. The name is `help-` and the id:

   ```sh
   "$PY" blender/help.py "$ART/try.png" 640 560 32 travel
   blender/render_all.sh "$PY" "$ART/renders" help-travel
   ```

   Keep the object in the frame of the others: about the same size, standing on the same line, with room for the shadow on the right.
5. Add `travel` to the list in `blender/help_pack.py`, and `help-travel` to the list in `blender/render_all.sh`, then pack:

   ```sh
   "$PY" blender/help_pack.py "$ART/renders"
   ```

6. Import `topic-travel.webp` in `src/lib/objects.ts` and add it to `OBJECTS`.
7. Give at least one article in `src/content/help/` the category `travel`. A topic without pages does not show.
8. Look at `/help/` and the article, light and dark, at 390 and 1512 px. Then do the checks.

## Checks before a change is done

```sh
npm run check                                                  # tests, build, dead links
npm run preview                                                # leave it running; it prints the address
node scripts/look.mjs http://localhost:4321/                   # side scroll, tables, weight, jumps, frames
node scripts/look.mjs http://localhost:4321/ "$ART/pictures"   # pictures at 390 and 1512, light and dark
npx lighthouse http://localhost:4321/ --only-categories=performance,accessibility,best-practices,seo --view
npx lighthouse http://localhost:4321/ --preset=desktop --view
```

`look.mjs` starts Chrome by itself and needs about a minute for the home page. Do nothing else meanwhile, or the frames are worse than they are.

Then look, with your own eyes:

- [ ] The object can be recognized at 72 px and has no pale edge, on white and on near black.
- [ ] Every shadow in the window falls the same way.
- [ ] Numbers, screws, slots and dial of the camera are as listed above.
- [ ] Text over the drawing reads as easily as text beside it.
- [ ] With "Reduce motion" on, every section shows its finished state.
- [ ] With JavaScript off, no section is empty.
- [ ] The Tab key reaches everything that can be clicked, and shows where it is.
- [ ] Safari, too. The scripts above only know Chrome.
- [ ] Apple's frames are upright, whole and uncovered, and show our app.
- [ ] No photo, capture, frame or texture from the private folder has got into the commit: `git status`, and `git diff --stat` for new files.

Lighthouse should say 100 in every category for the reading pages.

## Decisions

| Decision | Reason | Rejected |
|---|---|---|
| Looks are slides, the camera is a toaster | One picture explains library, slots and writing. It leaves room for jokes | A lantern that projects looks: beautiful and dark, but slots and library were hard to see in it. Kept in `prototypes/a/` |
| One color per section, slanted edges | Every feature gets its own place that people remember | One background for all, cards in a grid |
| One camera for every picture | A camera that changes from section to section looks like a mistake | Versions with a power cord, strap lugs, lamps and another dial |
| Slides carry a photo, a name and wear | A clean slide looks like an icon | Plain color chips |
| The hero is a Blender still, and WebGL draws the flight over it | It is complete at the first paint, and the shadows are right at every moment | A hero of CSS 3D layers: it flickered when one layer faded while another changed its order, and shadows had to be painted into the slides |
| Shadows are computed where they fall | A painted shadow turns with the slide and gives it away | Shadows painted into slides |
| The Duo is seen through the front display while it opens | You keep reading the app while it unfolds, which is the point | A toy phone in ivory and red leather that opened like a notebook; a phone that turned on its edge |
| The blur of the opening Duo is made from blurred copies | It is smooth at every size | The browser's own smaller texture levels: blocky |
| At rest the Duo is a picture in Apple's frame, in motion our own model | Apple's frame may not move | Animating the frame |
| The iPhones in *read* and *pro* are our own model and lie on the table | They may tilt, and they share the light with the object beside them | Apple's frame next to a render; a flat list of slots without a phone |
| Two lying iPhones, one framed | Each shows a different screen | A third lying iPhone |
| The computer has a real keyboard, and its space bar works | On the Mac the space bar opens the same preview | One big red key |
| Giving a look away has its own half of the section with two boxes | It is a second idea, and it was lost as a footnote | A small picture in the corner |
| Only the Pro section holds the page | Cause and effect must be seen together | Holding other sections; scrolling that is taken over |
| The home page is light only | It is painted | A dark version of every section |
| Help: one object per topic, in one frame | The topics can be told apart at a glance and stay one family | Small line icons, a shield, an open padlock, a second scene with cables for `connect` and `fix` |
| Reading pages have a centered column with the title above it | Eyes start every line at the same place, on every page | Text at the left edge of a wide window |
| The profile format page starts with the AI prompt | Most people have settings in some other form and want a file | Starting with the reference |
| All words are in the page, also the table of keys | The browser's Find works | Folded tables |
| No web fonts, no libraries for art or movement | Weight, and nothing to update | |

## Assets

"Private" means: in the private asset folder and never in this repository.

### What the scripts read

| Script | Reads from the private folder |
|---|---|
| `textures.py` | `kit/photos/*.jpg`, `kit/photos/credits.json` |
| `mounts.py` | `kit/screens-next/`: `mount-*.png`, `mac-quicklook-*-wide-light.png`, `iphone-quicklook-*-light.png`, `iphone-camera-slots-light.png`, `iphone-companion-lockscreen.png`; `kit/photos/tulip-velvet.jpg` |
| `build_images.py` | `kit/screens-next/`, `kit/bezels/`, `kit/bezels-duo/`, `kit/icon/icon-light-1024.png` |
| `follow_pack.py`, `loupe_pack.py` | `kit/screens-next/iphone-camera-*.png` |
| `viewer_pack.py` | `kit/screens-next/`: `mac-quicklook-*`, `iphone-quicklook-*` |
| all scenes | `blender/tex/`, made by the first two |
| `flight_pack.py`, `help_pack.py`, `guide_pack.py` | nothing |

### Where everything comes from

| Asset | Source | License and credit | Where |
|---|---|---|---|
| Renders, line drawings, own phone models | this repository | ours | repository |
| App icon and α (`alpha-glyph.svg`) | ours | ours | α in the repository, icon masters private (`kit/icon/`) |
| App captures | our app; each folder's `README.md` says which build and state | ours. The lock screen captures also show Apple's wallpaper, which must not get into a picture | masters private (`kit/screens*`), finished pictures in the repository |
| 16 sample photos | Wikimedia Commons, see below | CC0, no credit needed | originals private (`kit/photos/`); visible on slides, in captures and, Tulip Velvet, as the wallpaper of the phone in `topic-pro` |
| Parrots, the reference photo of the previews | image 23 of the Kodak image suite | The page carries the credit "Photo: Steve Kelly, Kodak image suite". Keep it wherever the parrots can be made out | private; only as part of captures and slides, 762 pixels wide at most |
| Eight free profiles on the light box | Veres Deni Alex | used with permission, on condition of name and link. The caption in *read* must stay | the names are printed on slides with our CC0 photos |
| iPad, iPhone, MacBook and iPhone Duo frames | Apple Design Resources | Apple Design Resources License (`kit/bezels-duo/` has the text): only for pictures of our app on Apple platforms, upright, whole and unchanged. No license for this repository extends to them. If Apple ends the license, the framed pictures have to go: `ipad`, `ipad-m`, `iphone`, `macbook`, `macbook-m`, `duo-open`, `duo-closed`, and `page-home` and `page-duo` in this guide | frames private (`kit/bezels/`, `kit/bezels-duo/`), finished pictures in the repository |
| App Store badge | Apple's marketing tools | App Store marketing guidelines: unchanged, at least 40 px high, one in a layout area, never tilted or animated | `public/app-store-black.svg`, `kit/badge/` |
| Textures (`tex/`) | made from the photos and captures | as their sources | private; made again by `textures.py` and `mounts.py` |
| Fonts: Helvetica, DIN Alternate, DIN Condensed, Andale Mono | macOS | part of macOS; only their shapes are in the renders | not in the repository and not in the private folder |
| San Francisco | the reader's device | never served by us | nowhere |
| Reference pictures (`kit/reference/`) | other people's websites | not ours. Only to look at, never to publish | private |

### Sample photos

All CC0, uploaded from Unsplash to Wikimedia Commons. The list is `kit/photos/credits.json`.

| Look | Photo |
|---|---|
| Spring Air | [Spring flower blossoms on branch (Unsplash)](https://commons.wikimedia.org/wiki/File:Spring_flower_blossoms_on_branch_%28Unsplash%29.jpg) |
| Coastline | [Waves (Unsplash EwRM05V0VSI)](https://commons.wikimedia.org/wiki/File:Waves_%28Unsplash_EwRM05V0VSI%29.jpg) |
| Tulip Velvet | [Patch of closed tulips (Unsplash)](https://commons.wikimedia.org/wiki/File:Patch_of_closed_tulips_%28Unsplash%29.jpg) |
| Warm Dust | [Hot air balloon in mountains (Unsplash)](https://commons.wikimedia.org/wiki/File:Hot_air_balloon_in_mountains_%28Unsplash%29.jpg) |
| Night Steel | [High Trestle Trail Bridge, Madrid, Iowa, United States (Unsplash F9o7u-CnDJk)](https://commons.wikimedia.org/wiki/File:High_Trestle_Trail_Bridge,_Madrid,_Iowa,_United_States_%28Unsplash_F9o7u-CnDJk%29.jpg) |
| Deep Water | [Splashing wave (Unsplash WUwKbFL81mw)](https://commons.wikimedia.org/wiki/File:Splashing_wave_%28Unsplash_WUwKbFL81mw%29.jpg) |
| October | [Bucharest park benches (Unsplash)](https://commons.wikimedia.org/wiki/File:Bucharest_park_benches_%28Unsplash%29.jpg) |
| Cape Gold | [Table Mountain (Unsplash)](https://commons.wikimedia.org/wiki/File:Table_Mountain_%28Unsplash%29.jpg) |
| Quiet Pines | [Heavy fog above a forest (Unsplash)](https://commons.wikimedia.org/wiki/File:Heavy_fog_above_a_forest_%28Unsplash%29.jpg) |
| City Amber | [Singapore night (Unsplash)](https://commons.wikimedia.org/wiki/File:Singapore_night_%28Unsplash%29.jpg) |
| Window Light | [Flower Vase (Unsplash)](https://commons.wikimedia.org/wiki/File:Flower_Vase_%28Unsplash%29.jpg) |
| Northern | [Lofoten, Norway (Unsplash)](https://commons.wikimedia.org/wiki/File:Lofoten,_Norway_%28Unsplash%29.jpg) |
| Morning Fog | [Fog over the countryside (Unsplash)](https://commons.wikimedia.org/wiki/File:Fog_over_the_countryside_%28Unsplash%29.jpg) |
| Meadow | [Fragrant chamomile (Unsplash)](https://commons.wikimedia.org/wiki/File:Fragrant_chamomile_%28Unsplash%29.jpg) |
| Blue Hour | [Hazy mountaintops at dusk (Unsplash)](https://commons.wikimedia.org/wiki/File:Hazy_mountaintops_at_dusk_%28Unsplash%29.jpg) |
| Dusk Grid | [Shiba-koen, aerial view on Tokyo Tower at dusk (Unsplash)](https://commons.wikimedia.org/wiki/File:Shiba-koen,_aerial_view_on_Tokyo_Tower_at_dusk_%28Unsplash%29.jpg) |

The eight free profiles use eight of the same photos. `textures.py` says which.
