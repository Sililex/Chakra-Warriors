# Chakra Warriors

An open-world ninja action RPG made with Godot 4.7, set in the Naruto universe. Five great villages, clans, chakra natures, tailed beasts, rank exams (Academy → Genin → Chūnin → Jōnin → ANBU → Kage), missions, the Bingo Book, friendships, marriage and family, and training your own genin team.

> **Fan game.** Chakra Warriors is a free, non-commercial fan project. It is not affiliated with or endorsed by the official Naruto franchise. No canon characters appear in the game; you create your own ninja.

## Features

- **Create your own ninja**: clan, home village, chakra nature, looks and outfit
- **1300+ jutsu**: ninjutsu, genjutsu, taijutsu and kekkei genkai, learned by practice
- **Dōjutsu**: Sharingan, Mangekyō Sharingan, Byakugan, Rinnegan and more
- **Hand seals**: your character weaves the real seal sequence of each technique
- **Susanoo, Sage Mode, the Eight Gates, tailed beast modes**
- **Huge open world**: the five great villages and the lands between them
- **RPG systems**: missions from D to S rank, Bingo Book bounties, outfits and gear, rank progression
- **Life sim**: friends, rivals, marriage, children, aging and passing on your legacy
- **Story cutscenes**

## How to play

**With the launcher (recommended):** download `ChakraWarriorsLauncher.exe` from the latest release on the **Releases** page,
put it in an empty folder (for example `C:\Games\Chakra Warriors`) and run it. It downloads the game, installs it next to
itself and updates it automatically every time you open it. Press **Play** to start. Your saves are kept in a separate
folder and are never touched by updates.

**The game only works through the launcher.** Do not download the `.cwp`, `.cwm` or `.zip` files on the Releases page by hand:
they are not the game itself, only data the launcher reads.

**Why?** GitHub does not allow files over 2 GB, and the game is over 6 GB. So it is uploaded in compressed parts that only the launcher can put back together. This also means later updates download only what changed, not the whole game.

### My antivirus or browser says the launcher is a virus

This is a false positive. Some antivirus programs and browsers block the launcher, and Chrome may delete it without asking.

**Why does it happen?**
- The launcher is not digitally signed. Signing certificates cost money, and this is a free fan game.
- It is a brand new file that few people have downloaded, so antivirus programs do not know it yet.
- It downloads files from the internet, installs them and updates itself. That is its job, but some malware behaves the same way, so automatic checks can get it wrong.

**You can check it yourself:** the launcher's full source code is [here](https://github.com/Sokucushindo/Chakra-Warriors/blob/main/launcher/Launcher.cs).

**What can you do?**
1. If you already have an older launcher, just open it. It should update itself.
2. Update Windows Security (Virus & threat protection > Protection updates) and download the launcher again.
3. If it is still blocked and you trust the file, open Windows Security > Protection history, find the launcher and choose Actions > Allow. Then download it again.

You do not need to turn off your antivirus. Only download the launcher from this GitHub page.

### Language

The game starts in English; you can switch the language in the settings.

### Controls

| Key | Action |
|---|---|
| W A S D | Move |
| Space / Ctrl / Shift | Jump / long leap / dash |
| Left click / Right click | Attack / block |
| 1–9 | Jutsu slots |
| ` / 0 | Previous / next jutsu build |
| G | Summon / dismiss your contract animal |
| Q | Kawarimi (substitution) |
| C | Charge chakra |
| R / T | Throw / switch throwing tool |
| E or middle click | Lock on target |
| F | Interact / talk |
| H / Y / O | Salve / pill / switch pill |
| V | Dōjutsu: open / close eyes (hold: Susanoo) |
| B | Selected mode (Tab > Modes): open / next tier; hold to close; jinchūriki with no mode on: hold to enter the mindscape |
| Z | Lay Low (blend in / hide) |
| X | Notification box |
| Caps Lock / Alt / P | Walk / weapon stance / weights (Omori) |
| N | Draw weapon |
| J / U | Summon command / summon special |
| L | Switch map marker (mission, friend, wanted, target) |
| Tab / I / K / M | Ninja menu / inventory / jutsu / map |
| Esc | Pause |

## Building from source

1. Download Godot 4.7.2 and place it in the `tools/` folder.
2. Run `python build.py main`. The exe is written to the `Oyun/` folder.

The launcher (`launcher/Launcher.cs`) is built with `python tools/build_launcher.py` (it uses the .NET Framework compiler that ships with Windows).

The Godot project lives in `godot/`. Tests are in `godot/tests/` and run with `--test=res://tests/<name>.gd`.
