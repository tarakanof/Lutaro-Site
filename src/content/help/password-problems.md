---
title: Wrong password, or a password you don’t know
description: Lutaro asks for a camera password, refuses it, or keeps asking. Find the message you see and get connected again.
category: fix
order: 2
platforms: [iphone, ipad, mac]
keywords: [asked for a password, camera rejected this user name or password, still releasing its previous secure session, incorrect password, login failed, access authen, keeps asking, wait about a minute]
related: [access-authentication, security-key-changed, turn-on-pc-remote, connect-without-password]
checked: 2026-12-31
---
The password Lutaro wants is the camera’s own. It’s on the camera’s screen:

```menu
Network → Network Option → Access Authen. Info
```

## “The camera rejected this user name or password”

Type both again, exactly as shown. Watch for capital letters, and for O and 0, or l and 1. If you can’t read it, make a new password on the camera under **Access Authen. Settings** and use that one.

## “Didn’t accept the password Lutaro saved for it”

The password changed on the camera, for example after a reset. Read the new one from the camera and type it in. Lutaro may also tell you that the [security key changed](/help/security-key-changed/). After a new password, that’s normal.

## “The camera is still releasing its previous secure session”

After you disconnect, a camera with a password needs about a minute before it lets anyone in again. Wait, then tap it again. If you can’t wait, turn PC Remote off and on in the camera.

## My camera has no password

Look at **Access Authen.** on the camera. If it says **Off** and Lutaro still asks, then PC Remote is off. The camera still answers on the network, and Lutaro takes that for a camera with a password. [Turn on PC Remote](/help/turn-on-pc-remote/) and try again.

## “It looks like Access Authen. is Off on the camera”

You typed the address by hand, and the switch in Lutaro doesn’t match the camera. Make **Access Authen.** the same in both places. On a Mac, choose **Edit…** next to the camera and set **Access Authentication** to **Auto**. The other way round, the message is **“This camera has Access Authen. on.”**

## “Closed the connection while Lutaro was signing in”

One of three things: the login is wrong, another app is connected to the camera, or the Wi-Fi dropped for a moment. Check them in that order.
