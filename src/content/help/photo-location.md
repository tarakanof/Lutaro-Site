---
title: Add GPS location to your Sony photos
description: Your iPhone can send its position to your Sony camera, which writes it into each new photo. Set up location in Lutaro Pro step by step.
category: pro
order: 2
platforms: [iphone, ipad]
pro: true
keywords: [gps, geotag, geotagging sony, location information link, a6700 gps, where was this photo taken, map, start gps only, precise location, creators' app location]
related: [companion-problems, white-balance-follow, camera-hotspot, lutaro-pro, wake-camera]
checked: 2026-12-31
---
Most Sony cameras have no GPS. Your iPhone does. Lutaro sends your position to the camera over Bluetooth, and the camera writes it into new photos. Your phone can stay locked in your pocket.

## Before the first time

**On the camera:**

```menu
All cameras | Network → Bluetooth → Bluetooth Function = On
All cameras | Network → Bluetooth → Bluetooth Rmt Ctrl = Off
α6700, α7C II, α7CR | Network → Cnct./PC Remote → Cnct. while Power OFF = Off
Most other recent cameras | Network → Cnct./Remote Sht. → Cnct. while Power OFF = Off
```

The last one lets location start again when you switch the camera on. If you set it to **On**, Lutaro can [wake the camera](/help/wake-camera/) instead. You can’t have both.

**Pair over Bluetooth.** If you’ve only used home Wi-Fi or a cable, the camera isn’t paired yet. [Connect once through the camera’s hotspot](/help/camera-hotspot/).

**In Creators’ App**, turn off location for this camera. A camera takes its position from one app at a time.

## Start

1. Connect the camera in the **Camera** tab.
2. Tap **Companion**.
3. Turn on **Location**.
4. Your iPhone asks for your location. Choose **Allow While Using App** and leave **Precise** on. Lutaro never asks for “Always”, not even for a locked phone.
5. Wait until it says **Sending**.

You can lock your phone now. A card on the lock screen shows what’s going on.

![Camera Companion with Location and White balance follow turned on](../../assets/help/companion.png)

## Location only, to save battery

You don’t need Wi-Fi for this. With nothing connected, touch and hold your camera in the **Camera** tab and choose **Start GPS Only**.

## Stop

- **Stop Companion**, or **Stop** on the lock screen, ends it for now. The next time you connect this camera, it starts again.
- Turn the **Location** switch **off** to end it for good.
- **Disconnect** closes the Wi-Fi connection only. Location keeps working.

It also stops when the camera has been gone for two hours. You can choose one, two or four hours under **Stop after**.

## Check that it works

Take a photo outdoors and look for the location in the photo’s details on your computer or phone. Do this once before a trip.

## GPS, older photos and privacy

- Photos you already took don’t get a location.
- Indoors, your phone may not know where it is. Lutaro then says **Waiting for GPS** and sends nothing old.
- An iPad without mobile data has no GPS, so its position is rough.
- Your position goes only to your camera. Lutaro doesn’t store it, and we never see it. But your photos now contain the place. Think about that before you post them.
