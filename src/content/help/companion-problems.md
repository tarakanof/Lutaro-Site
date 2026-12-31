---
title: "Camera Companion problems: location or white balance stopped"
description: Camera Companion says Needs you, WB paused, Waiting for GPS or Camera off? Find the word you see and get it going again.
category: pro
order: 4
platforms: [iphone, ipad]
pro: true
keywords: [needs you, wb paused, wb not set, waiting for gps, camera off, not updating, connect again, resume, no location in photos, stopped, live activity, retries stopped, lock screen]
related: [photo-location, white-balance-follow, bluetooth-problems, permissions, wake-camera]
checked: 2026-12-31
---
Tap **Companion** in the **Camera** tab. The line under each switch says what’s wrong.

## What the words mean

| Word | Meaning | Do this |
|---|---|---|
| **Sending**, **Working** | All good | Nothing |
| **Waiting** | Looking for the camera | Turn the camera on and keep it close |
| **Waiting for GPS** | Your phone doesn’t know where it is | Go outside or near a window |
| **Camera off** | The camera is off or too far away | Turn it on and keep it close. Companion continues |
| **Needs you** | It stopped and needs a tap | See below |
| **WB paused** | Location works, the camera’s Wi-Fi doesn’t | Tap **Connect Again** |
| **WB not set** | Lutaro didn’t change the white balance for this slot | Read the line for the reason |
| **Not updating** | Lutaro isn’t running any more | Open Lutaro |

## “Needs you”

**The camera accepts connections while off.** Lutaro stops, because every try would wake your camera and use its battery. Turn the camera on, then tap **Resume** on the lock screen or **Connect Again** in Lutaro. To avoid this from now on, set **Cnct. while Power OFF** to **Off**. [Where it is](/help/wake-camera/).

**“Another app is sending its position to the camera.”** Turn off location in Sony’s Creators’ App, then tap **Try Again**.

**“Allow Location with Precise Location for Lutaro in Settings”** Tap **Open Settings** and choose **While Using the App**, with **Precise Location** on.

**“No saved camera answered. Turn the camera on and try again”** The camera is off, or it isn’t paired over Bluetooth. [Pair it once through its hotspot](/help/camera-hotspot/).

**“Bluetooth is turned off in Lutaro’s settings.”** Lutaro has its own switch: **Settings ▸ Bluetooth**.

## It’s on, but my photos have no location

- Did it say **Sending** when you took the photo? Photos from the first seconds after the start may have no location.
- Was Lutaro closed? If you swipe it away in the app switcher, Companion stops. Just lock your phone instead.
- Did your phone restart? Open Lutaro and connect again.
- Is it on for this camera? Each camera has its own switch.

## White balance doesn’t come back after a break

If the camera was off for more than a minute, its Wi-Fi may need help. Tap **Connect Again**. If that doesn’t help, switch the camera off and on, then tap it in the **Camera** tab.

At home, turn on **Keep trying Wi-Fi** in the Companion page. Lutaro then looks for the camera for up to ten minutes.

## The camera’s red lamp stays on after I switch it off

With **Cnct. while Power OFF** on, an α6700 can stay awake for a few minutes after you switch it off. That’s normal.

## No card on the lock screen

Turn on **Live Activities** for Lutaro in your iPhone’s settings. Companion also works without the card.
