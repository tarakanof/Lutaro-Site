---
title: Keep your library in sync with iCloud
description: Have the same looks on iPhone, iPad and Mac with iCloud. Turn it on or off, see what syncs, and fix it when it doesn’t.
category: library
order: 6
platforms: [iphone, ipad, mac]
keywords: [icloud drive, sync not working, turn on sync, keep library local, copy to icloud, not now, other device, storage, on this device, custom folder, conflict]
related: [profiles-missing, share-backup, saved-cameras, settings-reference]
checked: 2026-12-31
---
Lutaro has no sync button. If iCloud Drive is on, your library is in iCloud, on every device with the same Apple Account.

## Check if it’s on

- **iPhone and iPad:** **Settings ▸ Library ▸ Storage** says **iCloud** or **On This Device**.
- **Mac:** **Settings ▸ Library** says **Kept in iCloud** or **Local library**.

## Turn it on

1. Sign in to the same Apple Account on all devices.
2. In your device’s own settings, open your name ▸ **iCloud** ▸ **iCloud Drive** and turn it on. Turn it on for Lutaro there too.
3. Close Lutaro and open it again.

If you already have looks on this device, Lutaro asks **“Keep Your Library in iCloud?”**

| Choice | What happens |
|---|---|
| **Copy to iCloud** | Your looks are copied to iCloud. The old files also stay on this device |
| **Keep Library Local** | This device keeps its own library from now on |
| **Not Now** | Lutaro asks again next time. Until then you see only the looks in iCloud |

## Turn it off

If Lutaro asks **“Keep Your Library in iCloud?”**, choose **Keep Library Local**. If it doesn’t ask:

1. [Export your library](/help/share-backup/) first. The library stored on this device can be old or empty.
2. Turn off iCloud Drive for Lutaro in your device’s settings, and open Lutaro again.
3. If looks are missing, import your export.

The looks in iCloud stay there for your other devices.

To use iCloud again after **Keep Library Local**, choose **Settings ▸ Library ▸ Use iCloud Library**, or **Reset to Default** on a Mac. If you turned off iCloud Drive, turn it on again and reopen Lutaro.

## What syncs

- **Yes:** looks with their settings, tags, favorites, notes, white balance, photos and LUTs.
- **No:** app settings, sorting, and the app icon.
- **Camera logins** use iCloud Keychain and have [their own switch](/help/saved-cameras/#logins-on-your-other-devices).

## A change doesn’t show up

- Both devices need internet. Open Lutaro on both and wait a minute.
- Pull the library down on iPhone. On iPad and Mac, choose **File ▸ Reload Library**.
- Check that your iCloud storage isn’t full.

> [!WARNING]
> Don’t edit the same look on two devices while one is offline. The newest change wins, and the other is dropped without a message.

## Your own folder on a Mac

You can keep the library in a folder you choose: **Settings ▸ Library ▸ Choose…**. That Mac then uses the folder instead of iCloud and no longer matches your iPhone.
