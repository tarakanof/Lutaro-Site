# Home page art directions, stage 1

- `a/index.html`: the lantern. `b/index.html`: the toaster. Both are static; open them from disk.
- `blender/`: the scenes. `kit.py` holds the shared models, `scene_*` the heroes, `section_*` the feature props.

Re-render (Blender 5.0 as the `bpy` module, Python with Pillow and pillow-avif-plugin for the image steps):

    python blender/make_textures.py <kit>/photos tex
    python blender/scene_a.py out/F-a.png 2560 1460 96          # add "mobile" for the phone framing
    python blender/scene_a.py out/F-am.png 1170 1345 96 mobile
    python blender/section_a.py out/F-sa.png 1800 1600 64
    python blender/scene_b.py out/F-b.png 2560 1840 72
    python blender/scene_b.py out/F-bm.png 1170 1400 72 mobile
    python blender/section_b.py out/F-sb.png 1600 1600 64
    python build_images.py out <kit>

Test with a third of the size and 32 samples; that takes a few seconds. `BORDER=x0,x1,y0,y1` (0 to 1) renders only part of a `scene_b` frame.

`shoot.sh` captures both pages, `audit.mjs` measures text contrast against the rendered pixels and checks for sideways scroll.
