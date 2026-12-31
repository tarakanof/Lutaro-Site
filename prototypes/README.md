# The art direction not taken

`a/index.html` is the lantern, the alternative to the home page that was built. It is static: open it from disk.

Its scenes are in `../blender/alternative/` and use the textures that `../docs/design-guide.md` explains how to make:

    python ../blender/alternative/scene_a.py out/F-a.png 2560 1460 96
    python ../blender/alternative/scene_a.py out/F-am.png 1170 1345 96 mobile
    python ../blender/alternative/section_a.py out/F-sa.png 1800 1600 64
    python build_images.py out <kit>
