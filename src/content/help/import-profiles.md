---
title: Import looks and recipes into Lutaro
description: Open a .profile or .lutaroprofiles file, or add a recipe from a website. If Lutaro asks about Incomplete Profiles, this page says what to choose.
category: library
order: 4
platforms: [iphone, ipad, mac]
keywords: [incomplete profiles, fill with defaults, import file, open profile file, zip, csv, unsupported profile format, download recipe, airdrop, chatgpt, ai, cube, lut, duplicate, overwrite]
related: [share-backup, create-profile, profiles-missing, photos-and-previews]
checked: 2026-12-31
---
You can import looks from friends and recipes you find online.

## Open a file

| File | What it is | How to open it |
|---|---|---|
| **.profile** | One look, as text | Tap or double-click it, or use **Import…** |
| **.lutaroprofiles** | One or more looks with photos | Tap or double-click it, or use **Import…** |
| **.zip** | The same, zipped | Use **Import…** |
| **.csv** | A table of looks | Use **Import…** |

- **iPhone and iPad:** in the **Library**, tap **+** and choose **Import…**. If a file came by AirDrop or mail, save it to **Files** first if it doesn’t open.
- **Mac:** **File ▸ Import Profiles…**, or **⇧⌘I**. You can also drag **.profile** and **.lutaroprofiles** files into the window. Dragging a .zip, .csv or folder does nothing.

## “Incomplete Profiles”

The file doesn’t mention every setting, and Lutaro asks what to do with the gaps. Short files made by hand or by an AI chat always bring this up.

For most files, choose:

1. **Missing settings:** **Fill with defaults**
2. **White Balance:** **Set for all**, and leave it on **Auto**
3. **Import**

If the website names a white balance, set that one instead of Auto.

![The Incomplete Profiles question with Fill with defaults chosen](../../assets/help/incomplete-profiles.png)

## A recipe from a website

Lutaro can’t import a web page. You have two ways:

- [Make a new look](/help/create-profile/) and type in the numbers.
- Let an AI chat turn the page into a file. We wrote [a ready-made prompt](/format/) for that. Check the numbers against the page, because AI chats make mistakes.

## I imported a file and my changes are gone

If the file came from your own library, for example an old export, Lutaro recognizes the look and updates it with the file’s values. It goes by a hidden ID, not by the name. To keep both, copy your version before you import. On a Mac, press **⌘D**. On iPhone and iPad, change any value, tap **Save…**, choose **Save as New…**, and set the value back in the copy.

## It doesn’t work

- **“unsupported profile format”**: Lutaro reads its own files. It can’t open LUTs (.cube), Lightroom presets, PDFs or screenshots as looks.
- **“expected key=value”**: there’s a mistake in the text. The number after the file name is the line. [See how a file is written](/format/).
- **“no importable profiles found”**: the .zip has no looks in it.
- **On a Mac, the file is called “name.profile.txt”:** TextEdit added the ending. Remove **.txt**, and save it with **Format ▸ Make Plain Text**.
- **A CSV from Excel or Numbers:** save it as CSV UTF-8 with commas.
