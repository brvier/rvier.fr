---
title: 'Hlekkr : synchroniser mes dossiers d''un appareil à l''autre, sans serveur'
seoTitle: 'Hlekkr : synchronisation pair à pair, sans serveur'
date: '2026-12-09'
lang: fr
description: 'J''ai publié Hlekkr, un outil de synchronisation de dossiers pair à pair entre Linux et Android, chiffré en post-quantique et sans serveur tiers. Pourquoi je l''ai écrit, ce qu''il fait, ce qu''il garantit et ses limites.'
ogDescription: 'Hlekkr synchronise mes dossiers entre mes machines Linux et mon téléphone, sans serveur entre les deux, chiffré en post-quantique.'
keywords: Hlekkr, synchronisation, pair à pair, Syncthing, chiffrement post-quantique, ML-KEM, ML-DSA, TLS 1.3, Go, Android, Linux, Omarchy, Raspberry Pi, auto-hébergement, agents de code
summary: 'Pourquoi j''ai écrit Hlekkr, un outil de synchronisation pair à pair pour Linux et Android : des erreurs visibles, rien de perdu, l''appairage par QR code, le chiffrement post-quantique de la bibliothèque standard de Go, et un nœud non fiable qui garde des copies sans pouvoir les lire.'
---

Ce matin, j'ai publié Hlekkr. C'est un outil qui garde les mêmes dossiers sur mes ordinateurs et sur mon téléphone. Les appareils se parlent directement : pas de compte, pas de serveur tiers entre eux. Le nom vient du vieux norrois et désigne le maillon d'une chaîne.

## Pourquoi

Mon dossier `Org/`, celui de [ma vie en texte brut](ma-vie-en-texte-brut-avec-planova-FR), vit sur mon téléphone, sur mes portables et sur d'autres machines. Pour le garder à jour partout, j'utilise Syncthing depuis des années.

Syncthing est un bon outil. C'est un projet plus ancien, porté par bien plus de contributeurs, et Hlekkr ne fait pas tout à fait la même chose. Mais à l'usage, trois choses me gênaient :

- des erreurs de synchronisation que je ne voyais pas ;
- l'appairage d'un nouvel appareil, laborieux ;
- aucune protection post-quantique sur l'échange de clés.

Je voulais aussi que les photos du téléphone partent sur mes machines dès qu'elles sont prises.

Plutôt que de bricoler autour, j'ai écrit l'outil que je voulais.

## Ce qu'il fait

Un même cœur, écrit en Go, tourne partout : un démon sous Linux, une application sous Android.

Sur le même réseau, les appareils se trouvent seuls, sans règle de pare-feu à ajouter. Hors de chez moi, ils se rejoignent par un pivot : une machine toujours allumée et joignable depuis Internet, un Raspberry Pi à la maison par exemple.

Pour ajouter un appareil, j'affiche un QR code sur un appareil du groupe et je le scanne avec le nouveau, ou je colle la chaîne qui va avec. Le code vaut cinq minutes et ne sert qu'une fois. Les autres membres apprennent l'arrivée du nouveau par une annonce signée : pas besoin de refaire l'appairage sur chacun.

Une machine qui n'est pas à moi, un serveur loué par exemple, peut entrer dans le groupe comme nœud non fiable. Elle garde des copies chiffrées et les relaie, sans voir ni les noms ni le contenu des fichiers. Avec une fiche de secours imprimée, un nouvel appareil peut tout restaurer depuis elle seule.

Côté interfaces, il y a `hlekkrctl` dans un terminal (et `hlekkrctl ui` en plein écran, y compris en SSH sur le Raspberry), un panneau dans la barre d'Omarchy, une application de bureau en Qt et l'application Android.

## Deux règles

La première : ne jamais perdre de données. Un fichier qu'une synchronisation remplace ou supprime part dans la corbeille du dossier, gardée un an. Un fichier modifié sur deux appareils garde ses deux versions. Un dossier dont le disque n'est pas monté ne propage aucune suppression, et plus de 500 suppressions d'un coup attendent ma confirmation.

La seconde : rien n'est caché. Un fichier en erreur, un conflit, un appareil absent, un pivot injoignable : chaque anomalie s'affiche dans `hlekkrctl status`, dans le panneau et en notification, avec l'action qui la résout. Les problèmes d'un appareil se voient aussi depuis les autres : je surveille le Raspberry, qui n'a pas d'écran, depuis mon portable.

C'est la raison d'être du projet. Une synchronisation ne sert à rien si je ne sais pas quand elle ne marche pas.

## Du post-quantique, sans cryptographie maison

Pourquoi du post-quantique pour des fichiers personnels ? Parce qu'un échange enregistré aujourd'hui pourra être déchiffré le jour où un ordinateur quantique suffisant existera. Mes notes, mes photos et mes documents doivent rester privés plus longtemps que ça.

Je n'ai rien inventé. Tout vient de la bibliothèque standard de Go. Chaque connexion est en TLS 1.3 avec l'échange de clés hybride X25519MLKEM768, sans repli vers un échange classique. Chaque appareil prouve son identité par deux signatures, Ed25519 et ML-DSA-65. La façon dont ces briques sont assemblées est décrite dans `docs/CRYPTO.md`, écrit avant le code.

Décrite ne veut pas dire auditée : le projet ne l'a pas été.

## Construit avec un agent

Comme tout ce que je code depuis [six mois](six-mois-sans-ecrire-une-ligne-de-code-FR), Hlekkr a été écrit par un agent. J'ai rédigé la spécification : le contexte, l'architecture, les règles (ne jamais inventer de cryptographie, ne jamais perdre de données) et un découpage en phases avec leurs critères d'acceptation. L'agent avançait phase par phase, et chaque décision prise en route est notée dans `docs/DECISIONS.md`. Il a fallu une semaine, du 3 au 8 décembre, pour passer des premières expériences à la version 0.12.

## Où j'en suis

Je commence à l'utiliser au quotidien, sur mon téléphone, deux portables, un Raspberry Pi, une VM dans une infrastructure cloud et un VPS.

Ses limites, pour l'instant :

- c'est un projet personnel, non audité ;
- l'application Android se construit depuis les sources : aucun APK n'est publié, et elle n'est pas sur le Play Store ;
- la version macOS est compilée et testée par la CI, mais personne ne l'a encore lancée devant un écran ;
- il ne traverse pas les NAT et n'utilise pas de relais tiers : hors du réseau local, il faut un pivot joignable, donc un port ouvert.

## Pour l'essayer

Le site : [hlekkr.rvier.fr](https://hlekkr.rvier.fr). Le code, sous licence MIT : [github.com/brvier/hlekkr](https://github.com/brvier/hlekkr). PlaneTxt le propose déjà, à côté de Syncthing, pour synchroniser son dossier.

Les retours sont les bienvenus, surtout sur la cryptographie : les issues GitHub sont ouvertes.
