---
title: Camera not found? What to check
description: Lutaro can’t find your Sony camera on Wi-Fi? Go through these checks in order. Start by waking the camera and checking PC Remote.
category: fix
order: 1
platforms: [iphone, ipad, mac]
top: true
keywords: [no camera answered, no network to search, local network access is off, can't connect, won't connect, not showing up, not detected, scan finds nothing, not reachable, timed out, sony camera won't connect to iphone, "camera isn't reachable"]
related: [connect-over-wifi, bluetooth-problems, usb-problems, ip-address, password-problems]
checked: 2026-12-31
---
Half-press the shutter button, then tap **Scan** right away. If the camera still doesn’t show up, go through this list from top to bottom.

## 1. Wake the camera

A sleeping camera turns its Wi-Fi off, and many models fall asleep after one minute. A half-press of the shutter button wakes it.

If it falls asleep while you’re setting it up, give yourself more time:

```menu
Most cameras | Setup → Power Setting Option → Power Save Start Time
α7 V, α7R VI | Setup → Power Setting Option → Power Save
```

## 2. Check PC Remote

```menu
α6700, α7C II, α7CR | Network → Cnct./PC Remote → PC Remote Function → PC Remote = On
Most other recent cameras | Network → Cnct./Remote Sht. → Remote Shoot Function → Remote Shooting = On
```

If it’s off, your camera may show up under **Other Devices on This Network**, or Lutaro may ask for a password you don’t have.

## 3. Let Lutaro use your local network

If you tapped **Don’t Allow** earlier, Lutaro says **“Local Network Access Is Off”** or finds nothing.

- **iPhone and iPad:** open the **Settings** app ▸ **Apps** ▸ **Lutaro** and turn on **Local Network**.
- **Mac:** **System Settings ▸ Privacy & Security ▸ Local Network**, then turn on Lutaro.

If it’s already on, turn it off and on again.

## 4. Check that both are on the same Wi-Fi

- Look at the Wi-Fi name on the camera and on your device. They must match.
- The camera needs **Wi-Fi Connect = On** for home Wi-Fi.
- Don’t use the guest network. It often stops devices from seeing each other.
- Turn off **Airplane Mode** on the camera.

## 5. Close other camera apps

Quit Sony’s Creators’ App and Imaging Edge Desktop. The camera talks to one app at a time.

## 6. Turn off your VPN

A VPN can send Lutaro’s search to the wrong place. Turn it off and scan again.

## 7. Go around the problem

- [Type the camera’s IP address](/help/ip-address/).
- On an iPhone or iPad, [use a USB cable](/help/usb-cable/). It needs no network at all.

## What the message means

| Lutaro says | It means | Do this |
|---|---|---|
| **“No Camera Answered”** | The search ran, but no camera replied | Steps 1, 2 and 4 |
| **“No Network to Search”** | Your device isn’t on Wi-Fi | Join a Wi-Fi network, or use [the camera’s hotspot](/help/camera-hotspot/) or a cable |
| **“Local Network Access Is Off”** | Lutaro isn’t allowed to search | Step 3 |
| **“The camera isn’t on this network”** | It’s asleep, or its address changed | Step 1, then **Scan** and tap the new row |
| **“Camera isn’t reachable”** | PC Remote is off, or the camera sleeps | Steps 1 and 2 |
| **“Connection to the camera timed out”** | Weak Wi-Fi, or the camera is stuck | Move closer. Turn PC Remote off and on |
| **“A different camera answered at that address”** | Your router gave the address to another camera | Tap **Scan** and choose the right one |

Still nothing? [Send us a report](/help/send-report/) right after a failed try.
