---
title: 'Hlekkr: syncing my folders from one device to another, without a server'
seoTitle: 'Hlekkr: peer-to-peer folder sync, without a server'
date: '2026-12-09'
lang: en
translation: hlekkr-synchronisation-pair-a-pair-FR
description: 'I released Hlekkr, a peer-to-peer folder synchronization tool for Linux and Android, with post-quantum encryption and no third-party server. Why I wrote it, what it does, what it guarantees and its limits.'
ogDescription: 'Hlekkr syncs my folders between my Linux machines and my phone, with no server in between and post-quantum encryption.'
keywords: Hlekkr, synchronization, peer to peer, Syncthing, post-quantum encryption, ML-KEM, ML-DSA, TLS 1.3, Go, Android, Linux, Omarchy, Raspberry Pi, self-hosting, coding agents
summary: 'Why I wrote Hlekkr, a peer-to-peer synchronization tool for Linux and Android: visible errors, nothing lost, pairing by QR code, post-quantum encryption from the Go standard library, and an untrusted node that keeps copies without being able to read them.'
---

This morning, I released Hlekkr. It is a tool that keeps the same folders on my computers and on my phone. The devices talk to each other directly: no account, no third-party server between them. The name comes from Old Norse and means the link of a chain.

## Why

My `Org/` folder, the one from [my life in plain text](my-life-in-plain-text-using-planova-EN), lives on my phone, on my laptops and on other machines. To keep it up to date everywhere, I have been using Syncthing for years.

Syncthing is a good tool. It is an older project, backed by far more contributors, and Hlekkr does not do quite the same thing. But in daily use, three things bothered me:

- synchronization errors I did not see;
- pairing a new device, which was tedious;
- no post-quantum protection on the key exchange.

I also wanted the phone's photos to go to my machines as soon as they are taken.

Rather than tinkering around it, I wrote the tool I wanted.

## What it does

The same core, written in Go, runs everywhere: a daemon on Linux, an app on Android.

On the same network, the devices find each other on their own, with no firewall rule to add. Away from home, they meet through a hub: a machine that is always on and reachable from the Internet, a Raspberry Pi at home for example.

To add a device, I display a QR code on a device of the group and scan it with the new one, or paste the string that comes with it. The code is valid for five minutes and works only once. The other members learn about the newcomer through a signed announcement: no need to pair again with each of them.

A machine that is not mine, a rented server for example, can join the group as an untrusted node. It keeps encrypted copies and relays them, without seeing the names or the contents of the files. With a printed recovery sheet, a new device can restore everything from it alone.

As for interfaces, there is `hlekkrctl` in a terminal (and `hlekkrctl ui` full screen, over SSH on the Raspberry too), a panel in the Omarchy bar, a Qt desktop application and the Android app.

## Two rules

The first one: never lose data. A file that a synchronization replaces or deletes goes to the folder's trash, kept for a year. A file modified on two devices keeps both versions. A folder whose disk is not mounted propagates no deletion, and more than 500 deletions at once wait for my confirmation.

The second one: nothing is hidden. A file in error, a conflict, an absent device, an unreachable hub: every anomaly shows up in `hlekkrctl status`, in the panel and as a notification, with the action that resolves it. A device's problems can also be seen from the others: I monitor the Raspberry, which has no screen, from my laptop.

That is the reason the project exists. A synchronization is useless if I don't know when it is not working.

## Post-quantum, without home-made cryptography

Why post-quantum for personal files? Because an exchange recorded today could be decrypted the day a large enough quantum computer exists. My notes, my photos and my documents have to stay private longer than that.

I invented nothing. Everything comes from the Go standard library. Every connection uses TLS 1.3 with the hybrid X25519MLKEM768 key exchange, with no fallback to a classical exchange. Every device proves its identity with two signatures, Ed25519 and ML-DSA-65. How these pieces fit together is described in `docs/CRYPTO.md`, written before the code.

Described does not mean audited: the project has not been.

## Built with an agent

Like everything I have coded for the past [six months](six-months-without-writing-a-line-of-code-EN), Hlekkr was written by an agent. I wrote the specification: the context, the architecture, the rules (never invent cryptography, never lose data) and a breakdown into phases with their acceptance criteria. The agent moved forward phase by phase, and every decision made along the way is recorded in `docs/DECISIONS.md`. It took a week, from December 3 to 8, to go from the first experiments to version 0.12.

## Where I am

I am starting to use it every day, on my phone, two laptops, a Raspberry Pi, a VM in a cloud infrastructure and a VPS.

Its limits, for now:

- it is a personal project, not audited;
- the Android app is built from source: no APK is published, and it is not on the Play Store;
- the macOS version is built and tested by the CI, but nobody has run it in front of a screen yet;
- it does not traverse NATs and uses no third-party relay: outside the local network, you need a reachable hub, so an open port.

## Trying it

The website: [hlekkr.rvier.fr](https://hlekkr.rvier.fr). The code, under the MIT license: [github.com/brvier/hlekkr](https://github.com/brvier/hlekkr). PlaneTxt already suggests it, next to Syncthing, to sync its folder.

Feedback is welcome, especially on the cryptography: GitHub issues are open.
