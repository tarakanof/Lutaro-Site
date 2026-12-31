---
title: USB cable plugged in, but nothing happens
description: The Sony camera doesn’t show up or won’t connect over USB on iPhone or iPad. Check the cable, the USB mode, and the Camera permission.
category: fix
order: 6
platforms: [iphone, ipad]
keywords: [usb connection mode, cabled but, remote shoot pc remote, no usb, mass storage, mtp, camera access, charging only cable, not recognized]
related: [usb-cable, supported-cameras, permissions, camera-not-found]
checked: 2026-12-31
---
## No camera in the list

1. Open the **Camera** tab in Lutaro and keep it open.
2. Switch the camera on, then pull the cable out and plug it in again.
3. Try another cable. Many USB-C cables only charge. Look for one that says data or **USB 3**.
4. Check the permission: **Settings** app ▸ **Apps** ▸ **Lutaro** ▸ **Camera**. It must be on. Apple treats a camera on a cable as a video device.

## It’s in the list, but doesn’t connect

Plugging in the cable doesn’t connect on its own. Tap the row with the **USB** badge.

## “Cabled, but set USB Connection Mode to Remote Shoot (PC Remote)”

The camera is in a file copy mode. Change it and plug the cable in again:

```menu
α6700, α7C II, α7CR | Setup → USB → USB Connection Mode = PC Remote
Most other recent cameras | Setup → USB → USB Connection Mode = Remote Shooting
α7 V, α7R VI | Setup → USB → USB Cnct Mode (PORT1) = Remote Shoot/Trn.
FX2 | Setup → USB → USB Connection Mode = Remote Shoot/Trn.
```

If the camera asks what to do when you plug it in, choose **Remote Shoot (PC Remote)**, **Remote Shooting** or **Remote Shoot/Trn.**, not Mass Storage or MTP.

## “Connected over Wi-Fi - disconnect to use USB”

One connection at a time. Disconnect the camera in Lutaro first, then tap the USB row.

## “Cabled, but Lutaro doesn’t support this camera”

It’s another brand, or a Sony that can’t be controlled. [See which cameras work](/help/supported-cameras/).

## Small cameras: RX100 VII, RX0 II, ZV-1

These connect by cable only. Set **Setup → USB Connection → PC Remote**, and turn **Network → Ctrl w/ Smartphone** off. We haven’t tested them ourselves.
