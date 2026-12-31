---
title: Sony Picture Profile is greyed out
description: Picture Profile locked or greyed out on your Sony camera? Log Shooting is the usual reason. Turn it off on the α6700, FX3, ZV-E1 and others.
category: fix
order: 7
platforms: [iphone, ipad, mac]
top: true
keywords: [can't change picture profile, picture profile not available, picture profile is turned off, log shooting, flexible iso, cine ei, intelligent auto, pp off, pp8 missing, pp7, pp9, s-log3, a6700, a7c ii, zv-e10 ii]
related: [creative-look-greyed-out, picture-profile-or-creative-look, picture-profile-settings]
checked: 2026-12-31
---
On most recent Sony cameras the reason is **Log Shooting**. While it’s on, the camera fixes Picture Profile to **Off**.

## Turn off Log Shooting

```menu
Shooting → Image Quality/Rec → Log Shooting Setting → Log Shooting = Off
```

- **FX3 and FX30:** choose **Off**, not Flexible ISO, Cine EI or Cine EI Quick.
- **FX2:** there’s one setting for video and one for photos. Turn off both.
- **α7 IV, α7R V and α1** don’t have this setting. Look at the mode dial instead.

## Leave Auto mode

In the green **Auto** mode the camera decides most things itself. Turn the dial to **P, A, S or M**.

## Then connect again

If Lutaro said **“Picture Profile is turned off on your camera, so there’s nothing to read or write”**, change the setting on the camera first. Then disconnect and connect again in Lutaro. It doesn’t notice the change until you do.

## Where did PP7, PP8 and PP9 go?

Many newer cameras don’t have them: the α6700, α7C II, α7CR, α1 II, α9 III, FX2, FX3, FX30, ZV-E1, ZV-E10 II, and the α7S III from software 4.00. They have PP1 to PP6, PP10 and PP11.

PP8 was S-Log3. You can build it in any slot: Gamma **S-Log3**, Color Mode **S-Gamut3.Cine**, Detail Level **-7**. In Lutaro, make a profile with these values and write it to the slot you like.

## My video profile also shows up in my photos

Photos and video share one Picture Profile unless you separate them:

```menu
Setup → Operation Customize → Different Set for Still/Mv
```

Tick **Picture Profile** there.
