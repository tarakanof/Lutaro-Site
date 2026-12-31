---
title: Connect outdoors with the camera’s own hotspot
description: No Wi-Fi around? Lutaro uses Bluetooth to ask your Sony camera to start its own hotspot, then joins it. Set it up once with these steps.
category: connect
order: 6
platforms: [iphone, ipad]
keywords: [bluetooth, pair camera with iphone, no wifi, field, hiking, travel, camera hotspot, wi-fi direct, join network prompt, pair a camera, 5 ghz]
related: [bluetooth-problems, wake-camera, join-camera-wifi, iphone-hotspot, ways-to-connect]
checked: 2026-12-31
---
Your camera can make its own Wi-Fi hotspot. Lutaro starts it over Bluetooth, joins it, and connects. After the first setup, you only tap the camera’s name.

## Set up the camera, once

1. Turn on remote control:

```menu
α6700, α7C II, α7CR | Network → Cnct./PC Remote → PC Remote Function → PC Remote = On
Most other recent cameras | Network → Cnct./Remote Sht. → Remote Shoot Function → Remote Shooting = On
```

2. Turn on Bluetooth, and turn off the Bluetooth remote setting. Phones can’t pair while that one is on:

```menu
Network → Bluetooth → Bluetooth Function = On
Network → Bluetooth → Bluetooth Rmt Ctrl = Off
```

3. Turn **off** Wi-Fi Connect. If it’s on, the camera looks for your home network and doesn’t start its own:

```menu
Network → Wi-Fi → Wi-Fi Connect = Off
```

4. Make sure **Airplane Mode** on the camera is off.

## Pair, once

Pairing starts **on the camera**, not in the app.

1. On the camera, open:

```menu
Network → Bluetooth → Pairing
```

2. In Lutaro, open the **Camera** tab and tap **Scan**. Tap your camera.
3. Your iPhone asks to pair. Tap **Pair**.
4. If Lutaro shows **One-Time Camera Setup**, tap **Continue**.
5. Your iPhone asks if it may join the camera’s Wi-Fi. Tap **Join**.

If your camera uses a password, Lutaro offers to save it. [Where to find it](/help/access-authentication/).

## Every time after that

Turn on the camera, open the **Camera** tab, and tap the camera. It takes about half a minute. If your phone is on another Wi-Fi, Lutaro looks for the camera there first, and it can take a minute and a half.

## Mobile data, 5 GHz and going home

- **Your phone leaves its Wi-Fi** while it’s on the camera’s hotspot. Mobile data keeps working.
- **Fewer requests to join:** turn on **Settings ▸ Remember Camera Wi-Fi** in Lutaro.
- **Try 5 GHz first.** If your camera has it, it may reconnect faster. If your phone can’t see the hotspot, go back to 2.4 GHz:

```menu
Network → Wi-Fi → Wi-Fi Frequency Band
```

- **Back home**, turn **Wi-Fi Connect** on again if you want the camera on your home network.
- **On a Mac**, Lutaro can’t start the camera’s hotspot. [Join the camera’s Wi-Fi by hand](/help/join-camera-wifi/).
