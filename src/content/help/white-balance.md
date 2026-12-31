---
title: How white balance works with your looks
description: A Sony camera has one white balance for all Picture Profiles and Creative Looks. Lutaro saves one with every look and sets it when you apply it.
category: camera
order: 5
platforms: [iphone, ipad, mac]
keywords: [save white balance with picture profile, white balance per profile, kelvin, k, amber blue, green magenta, a-b g-m, drift, white balance differs from, wb shift, custom white balance]
related: [colors-changed, white-balance-follow, edit-active-look, match-badges, settings-reference]
checked: 2026-12-31
---
Film-style looks are often made for one exact white balance, such as 5500 K with a touch of amber. On the camera, that’s a separate setting, and there’s only one for everything. Switch from PP1 to PP3 on the camera, and the white balance stays where it was.

Lutaro solves this by saving a white balance with each look.

## What gets saved

- the mode, such as **Auto**, **Daylight** or a value in Kelvin
- the fine shift between amber and blue, and between green and magenta

Open a look and tap **White Balance** to change it.

![White balance in a look: a Kelvin value and the color shift](../../assets/help/editor-white-balance.png)

## When Lutaro sets it on the camera

- When you **apply** the look, unless you choose **Apply without White Balance**.
- When you **make a slot active** in Lutaro and the slot matches a look in your library.
- When you switch profiles **on the camera itself**, if you use [White balance follow](/help/white-balance-follow/) in Lutaro Pro.

A look that says **Auto** sets the camera to Auto.

## “White balance differs”

Lutaro tells you when the camera’s white balance isn’t the one saved with the active look. You choose:

- **Apply WB** (**Use Profile’s WB** on a Mac): set the camera to the look’s value.
- **Save to Profile**: keep the camera’s value and save it in the look. You see this only if you changed the camera’s white balance in Lutaro.
- Or close the message. Nothing changes.

![The message “White balance differs from Coastline” with Dismiss and Apply WB](../../assets/help/white-balance-differs.png)

If you don’t want to be told, turn off **White Balance Drift Alerts** in Lutaro’s settings. On a Mac it’s called **Notify When White Balance Drifts**.

## “(not supported)”

Your camera has modes that apps can’t set, such as **Custom 1–3**. Lutaro shows them, but can’t choose them for you.
