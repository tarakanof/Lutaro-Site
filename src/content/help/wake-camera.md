---
title: Wake your Sony camera from your phone
description: Lutaro can wake a sleeping or switched-off Sony camera over Bluetooth. Set it up once, and turn on the power switch before you write looks.
category: connect
order: 11
platforms: [iphone, ipad]
keywords: [turn on camera remotely, cnct. while power off, connect while power off, asleep, sleeping, power save, battery drain, wake over bluetooth, power on]
related: [camera-hotspot, bluetooth-problems, photo-location, connection-drops]
checked: 2026-12-31
---
If your camera is asleep or switched off, Lutaro can wake it over Bluetooth and connect.

## What you need

1. The camera is [paired with this phone over Bluetooth](/help/camera-hotspot/#pair-once). Do this first.
2. Bluetooth is on in the camera, and the camera accepts connections while it’s off:

```menu
All cameras | Network → Bluetooth → Bluetooth Function = On
α6700, α7C II, α7CR | Network → Cnct./PC Remote → Cnct. while Power OFF = On
Most other recent cameras | Network → Cnct./Remote Sht. → Cnct. while Power OFF = On
```

3. [PC Remote](/help/turn-on-pc-remote/) is on, and **Wi-Fi Connect** is **Off**, so the camera can start its hotspot.

Then tap the camera in Lutaro.

If you paired again, check **Cnct. while Power OFF** once more. The camera turns it off when a pairing is removed or fails.

## A woken camera starts its own hotspot

A camera woken by Bluetooth usually starts its own hotspot, even when you’re at home. Lutaro joins it.

To use your home Wi-Fi instead, turn the camera on with its power switch, and set **Wi-Fi Connect** to **On**. A camera that was only woken may not join your network.

> [!WARNING]
> Turn the power switch on before you write looks. Then connect again, and only then change anything. Changes made while the switch is off are lost, even if you turn it on afterwards. Lutaro reminds you: **“If its power switch is off, changes made in this session won’t be kept.”**

## Cnct. while Power OFF: On or Off?

You can’t have both of these at once:

| Setting | You get | You give up |
|---|---|---|
| **On** | Lutaro can wake the camera | Some battery while the camera is off. [Photo location](/help/photo-location/) pauses when you switch the camera off, and you start it again by hand |
| **Off** | Photo location starts again when you turn the camera on. Less battery use | Lutaro can’t wake the camera |

If you use location in Lutaro Pro, choose **Off**. Otherwise choose what you like.

The Mac can’t wake a camera, because the Mac app doesn’t use Bluetooth.
