---
title: Bluetooth or hotspot connection doesn’t work
description: The Sony camera won’t pair, Lutaro can’t start its hotspot, or your iPhone can’t join it. Fix each step, from pairing to joining the hotspot.
category: fix
order: 5
platforms: [iphone, ipad]
keywords: [won't pair, stale pairing, forget this device, couldn't talk to your camera over bluetooth, didn't publish a wi-fi hotspot, couldn't join, wake over bluetooth, no sony cameras found nearby, bluetooth rmt ctrl, pairing failed]
related: [camera-hotspot, wake-camera, usb-cable, join-camera-wifi]
checked: 2026-12-31
---
## The camera doesn’t appear, or won’t pair

Check these on the camera:

```menu
Network → Bluetooth → Bluetooth Function = On
Network → Bluetooth → Bluetooth Rmt Ctrl = Off
Network → Network Option → Airplane Mode = Off
```

Then start **on the camera**, not on the phone: open **Network → Bluetooth → Pairing**, and tap the camera in Lutaro.

Don’t look for the camera in your iPhone’s own Bluetooth settings. It has to be paired from the app.

On the iPhone, Bluetooth has three switches, and all must be on:

1. Bluetooth itself, in Control Center
2. permission for Lutaro, in **Settings ▸ Apps ▸ Lutaro**
3. Lutaro’s own **Bluetooth** switch, in Lutaro’s **Settings**

## It worked before, and now fails right away

The pairing is out of date. This happens after you reset the camera’s network settings. Clean up on both sides:

1. On the iPhone, open **Settings ▸ Bluetooth**, tap ⓘ next to the camera and choose **Forget This Device**. Do this first. Otherwise the iPhone won’t ask to pair again.
2. On the camera, remove your phone under **Network → Bluetooth → Manage Paired Device**.
3. On the camera, open **Network → Bluetooth → Pairing**.
4. Tap the camera in Lutaro and tap **Pair**.

## “Your camera didn’t publish a Wi-Fi hotspot to join”

The camera is looking for your home Wi-Fi instead of starting its own. Turn that off:

```menu
Network → Wi-Fi → Wi-Fi Connect = Off
```

Turn it on again when you want to use home Wi-Fi.

## “Couldn’t join your camera’s Wi-Fi hotspot”

- Your iPhone asked to join a network and the question was closed. Try again and tap **Join**.
- The phone can’t see the hotspot. Set the camera to 2.4 GHz:

```menu
Network → Wi-Fi → Wi-Fi Frequency Band = 2.4GHz
```

## “Joined your camera’s Wi-Fi hotspot but couldn’t connect”

Check that [PC Remote is on](/help/turn-on-pc-remote/), and that Lutaro may use your [local network](/help/permissions/).

## The camera won’t wake

Waking needs its own setting. See [Wake your camera from your phone](/help/wake-camera/).

## In a hurry?

[Use a USB cable](/help/usb-cable/). It skips Bluetooth and Wi-Fi.
