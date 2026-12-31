---
title: Connect a Sony camera to iPhone or iPad with a USB cable
description: A cable is the easiest way to connect a Sony camera to an iPhone or iPad. It needs a USB-C data cable and one USB setting on the camera, and no Wi-Fi or password.
category: connect
order: 9
platforms: [iphone, ipad]
keywords: [usb-c, wired, tether, usb connection mode, sel. when connect, camera permission, lightning, adapter, data cable, remote shoot pc remote]
related: [usb-problems, ways-to-connect, supported-cameras, permissions]
checked: 2026-12-31
---
A cable is the simplest way to connect. You don’t need a network or a password.

## What you need

- An iPhone or iPad with a **USB-C** port. We haven’t tested Lightning iPhones or adapters.
- A USB-C cable that carries data. Some cables only charge.
- On the Mac, connect [over Wi-Fi](/help/connect-mac/) instead.

## Steps

1. Set the camera’s USB mode, once:

```menu
α6700, α7C II, α7CR | Setup → USB → USB Connection Mode = PC Remote
Most other recent cameras | Setup → USB → USB Connection Mode = Remote Shooting
α7 V, α7R VI | Setup → USB → USB Cnct Mode (PORT1) = Remote Shoot/Trn.
FX2 | Setup → USB → USB Connection Mode = Remote Shoot/Trn.
```

2. Open the **Camera** tab in Lutaro and leave it open.
3. Plug in the cable and turn the camera on. If the camera asks what to do, choose **Remote Shoot (PC Remote)**, **Remote Shooting** or **Remote Shoot/Trn.**
4. Your camera appears in the list with a **USB** badge. Tap it. Plugging in the cable doesn’t connect on its own.
5. The first time, your device asks if Lutaro may use the **Camera**. Choose **Allow**. Apple counts a camera on a cable as a video device. Lutaro doesn’t use your phone’s own camera.

![The Camera tab on iPhone: a camera on a cable has a USB badge](../../assets/help/connect-list.png)

## Sockets, power and reconnecting

- If your camera has two USB sockets, use the **USB-C** one, not the small Micro USB. On the α7 V and α7R VI, use PORT 1.
- The camera’s screen shows that it’s under remote control. Its own buttons come back when you disconnect.
- After you pull the cable out, plug it in and tap the camera again. Lutaro doesn’t reconnect over a cable on its own.
- The camera may take power from your phone. To stop that, set **Setup → USB → USB Power Supply** to **Off**.
- [White balance follow](/help/white-balance-follow/) in Lutaro Pro needs Wi-Fi. It doesn’t work over a cable.
