# Writing help pages

One file is one page: `camera-not-found.md` is `/help/camera-not-found/`. Don't rename a file once it is public, because links and search engines remember it.

- **One question per page.** The title is what people type. Answer in the first two sentences, then the steps.
- **Simple English.** Short sentences, everyday words, "you". Explain a camera word the first time it appears.
- **On-screen words are bold and exact**, as the app or the camera shows them. A message is in bold and quotes, so a search for it finds the page.
- **Two sets of Sony names.** Show both: PC Remote (α6700, α7C II, α7CR) and Remote Shooting (most others).
- **Only what is true.** Tested means the α6700. The Mac connects over Wi-Fi. Pro runs on iPhone and iPad only. Never promise "every photo" or "every camera".
- **No pictures from Sony's manuals.** Sony doesn't allow it. Link to the manual page and write the menu path instead.
- `checked` is the day you compared the page with the app and Sony's guide.

Beyond Markdown (see `src/lib/help-markdown.mjs`):

    ```menu
    α6700, α7C II, α7CR | Network → Cnct./PC Remote → PC Remote Function → PC Remote = On
    ```

    > [!NOTE]
    > Also [!TIP] and [!WARNING].

Links inside the site start with `/`, for example `/help/usb-cable/`. The build adds the base path and stops on a dead link.

`top: true` puts a page under "Common questions" on the help home. Keep it to about eight pages.

Astro keeps the finished Markdown between builds. After a change in `src/lib/help-markdown.mjs`, build
once with `npx astro build --force`, or the pages keep their old markup.
