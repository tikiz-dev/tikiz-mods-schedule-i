# Tikiz German Translation for Schedule I

A German translation for [Schedule I](https://store.steampowered.com/app/3164500/Schedule_I/), written from scratch for game version 0.4.7f12. About 3,300 entries: menus, settings, quests, phone apps, messages and deals, dialogue, items, effects, shops, casino, police.

Eine deutsche Übersetzung für Schedule I, von Grund auf neu geschrieben. Du-Form, lockerer Ton. Namen von Personen, Läden, Regionen, Sorten und Fahrzeugen bleiben wie im Original.

![Deal im Handy](bilder/01-chat-deal.png)

## Install

1. Install [MelonLoader 0.7.3](https://github.com/LavaGang/MelonLoader/releases) and start the game once.
2. Download the ZIP from [Releases](../../releases) and extract it into the game folder (where `Schedule I.exe` is). It adds the folders `Mods`, `UserLibs` and `AutoTranslator`.
3. Start the game. It is German right away.

Do not combine it with another XUnity.AutoTranslator translation. Nothing is sent to the internet: no translation service is set in `Config.ini`.

## What is tested, what is not

Seen in the game: main menu, settings, save slots, character creation, quests, the phone with all apps, customer messages and the whole deal flow (request, counter-offer, time window, meeting place), supplier messages, contacts with effects, delivery orders, the management clipboard.

Not yet seen in the game: face-to-face dialogue with highlighted words, shop counters, casino tables, police encounters. The texts are translated, but a line may still show up in English or run long. Reports with a screenshot are welcome.

## How it works

The package uses [XUnity.AutoTranslator](https://github.com/bbepis/XUnity.AutoTranslator) 5.4.5 (MIT licence) with static translation files only. `XUnity.Common.dll` is adjusted for MelonLoader: the eight TextMeshPro type names in `XUnity.Common.Constants.UnityTypes` are changed from `TMPro.*` to `Il2CppTMPro.*`, otherwise TextMeshPro texts (main menu, quests) stay English. `werkzeug/common_anpassen.ps1` makes that change from the official file.

## Repository

- `quelle/` the translation, one entry per line as `English ⇒ Deutsch`. `sr:` and `r:` lines are patterns for texts the game assembles (product, price, name, place, time).
- `werkzeug/bauen.py` turns the source files into XUnity translation files and checks them (patterns, tags, duplicates).
- `werkzeug/paket.ps1` assembles the release ZIP.
- `Config.ini` the XUnity configuration shipped with the package.

Texts on the phone must not be longer than the English original, the game sizes message bubbles by the English text.

## Credits

XUnity.AutoTranslator by bbepis, MIT licence, see `LICENSE-XUnity.AutoTranslator.txt`. Schedule I is a game by TVGS. This is an unofficial fan translation.

Parts of this project were written with the help of AI.
