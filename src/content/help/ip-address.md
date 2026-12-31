---
title: Connect a Sony camera by IP address
description: When a search doesn’t find your Sony camera, type its IP address in Lutaro. The camera shows the address in its Wi-Fi menu.
category: connect
order: 13
platforms: [iphone, ipad, mac]
keywords: [enter ip manually, find ip address sony camera, display wi-fi info, static ip, vlan, vpn, 192.168.122.1, subnet, mesh]
related: [camera-not-found, connect-over-wifi, access-authentication, join-camera-wifi]
checked: 2026-12-31
---
An IP address is the camera’s number on your network. If the search doesn’t find the camera, type that number in Lutaro.

## Find the address

On home Wi-Fi or a phone’s hotspot, turn on **Wi-Fi Connect** on the camera. Then open:

```menu
Network → Wi-Fi → Display Wi-Fi Info.
```

It looks like 192.168.1.20. On the [camera’s own Wi-Fi](/help/join-camera-wifi/) it’s always **192.168.122.1**.

## Type it in

- **iPhone and iPad:** **Camera** tab ▸ **More Options** ▸ **Enter IP Manually**.
- **Mac:** open the camera list ▸ **Connect by IP address…**.

On iPhone and iPad, Lutaro checks the address while you type. It also sees if the camera wants a password and sets the **Access Authen.** switch for you. On a Mac, type the address and click **Connect**. If the camera needs a login, Lutaro asks.

## If it doesn’t answer

- **“Couldn’t reach this IP”** (iPhone and iPad): the camera is asleep, or PC Remote is off. Half-press the shutter and [check PC Remote](/help/turn-on-pc-remote/).
- **It worked yesterday:** routers give out new addresses. Look at the camera’s screen again. To stop this, reserve an address for the camera in your router.
- **“This camera needs a password”** (iPhone and iPad): turn on **Access Authen.** in Lutaro and type [the login](/help/access-authentication/).

![Enter Camera Details on iPhone, with the message that the address can’t be reached](../../assets/help/manual-ip.png)

## When you need this

- Your network has several parts, and the camera is in another one.
- Your device uses a VPN.
- A search takes long because the network is large.
