---
title: My photos turned blue or orange after applying a look
description: A look in Lutaro brings its own white balance, and a Sony camera has only one for all slots. Get your colors back and stop it happening again.
category: fix
order: 10
platforms: [iphone, ipad, mac]
top: true
keywords: [wrong colors, white balance changed, too warm, too cold, yellow, kelvin, auto white balance, awb, apply without white balance, strange colors, starter profiles]
related: [white-balance, apply-picture-profile, match-badges]
checked: 2026-12-31
---
The look changed your white balance. Every look in Lutaro can carry one, and film-style looks often need it. The eight starter profiles do too. For example, **Kodak Gold** sets a warm 8500 K and **Fuji 400H** a cool 3500 K.

Your camera has one white balance for all slots. So when you write a look to PP3, the white balance changes for all slots, even if you’re shooting with another one.

## Get your normal colors back

On the camera, set white balance to Auto:

```menu
Exposure/Color → White Balance → White Balance = Auto
```

Or in Lutaro, open the **Camera** tab, tap **White Balance** and choose **Auto**. On a Mac, open the camera’s slots and click **Edit…** next to **Camera White Balance**.

## Apply a look without its white balance

When Lutaro asks **“Apply … to PP3?”**, choose **Apply without White Balance**.

If you don’t see that choice, turn on **Confirm Before Applying** in Lutaro’s settings.

![The question before a look is written, with the choice Apply without White Balance](../../assets/help/apply-confirm.png)

## Change it for good

Open the look in your library, tap **White Balance**, choose **Auto** or the value you like, and save.

## It changed when I only switched slots

If you make a slot active in Lutaro and it holds a look from your library, Lutaro also sets that look’s white balance. That’s on purpose, so the look appears as it was made. It also happens when the slot is only *close* to a library look, 80 % or more. To limit it to exact matches, set **Match white balance** to **100 %**. [More about that](/help/match-badges/#how-close-is-close).

## The picture looks grey and flat instead

That’s a **log** or **HLG** profile. It’s meant to be colored later on a computer. See [Picture Profile settings explained](/help/picture-profile-settings/#gamma).
