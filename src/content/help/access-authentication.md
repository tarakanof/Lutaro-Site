---
title: "Sony Access Authentication: find the user name and password"
description: Lutaro or another app asks for your Sony camera’s user name and password? See where the camera shows them, how to make a new one, and what the fingerprint is.
category: connect
order: 4
platforms: [iphone, ipad, mac]
top: true
keywords: [access authen, access authen info, camera password, default password, forgot password, admin, ssh, fingerprint, login sony camera, where is the password, generate password]
related: [password-problems, connect-without-password, security-key-changed, privacy-security]
checked: 2026-12-31
---
The camera made its own user name and password at the factory. It isn’t your Sony account and it isn’t your Wi-Fi password. Read it from the camera’s screen:

```menu
Network → Network Option → Access Authen. Info
```

You see a user name, a password, and a long **fingerprint**.

## Type it into Lutaro

1. Tap your camera in Lutaro. The **Camera Password** question appears.
2. Type the user name and password exactly as the camera shows them. Capital letters matter.
3. Connect. Lutaro keeps the login in your device’s Keychain and doesn’t ask again.

> [!TIP]
> The factory password is hard to type. You can set an easier one on the camera, 8 to 16 characters, in **Access Authen. Settings**. Do it before you connect Lutaro for the first time.

## Should I turn it off instead?

We recommend that you leave it on. With **Access Authen.** on, the connection is encrypted. With it off, other people on the same network could read what your phone and camera say to each other, as Sony warns. Either way, use a network you trust.

```menu
Network → Network Option → Access Authen. Settings → Access Authen.
```

If you turn it off, you [approve each phone on the camera](/help/connect-without-password/) instead. On the α7 V and α7R VI it can’t be turned off.

## What is the fingerprint?

It’s the camera’s ID card. Lutaro remembers it the first time you connect. If a different device ever answers in the camera’s place, the fingerprint is different, and Lutaro stops and [warns you](/help/security-key-changed/).

## When you make a new password

After **Generate Password** or a change by hand:

- Lutaro’s saved login stops working. It asks you for the new one.
- The camera’s fingerprint can change too. Lutaro then asks if you trust the new key. That’s normal, because you made the change.
- To update it yourself, touch and hold the camera under **My Cameras** and choose **Edit Login**. On a Mac, choose **Edit…**.

## The camera asks for nothing, but Lutaro does

If the camera’s menu says Access Authen. is **Off** and Lutaro still wants a password, [PC Remote](/help/turn-on-pc-remote/) is probably off.
