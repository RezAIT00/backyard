# BACKYARD

**[Download for Windows](https://github.com/RezAIT00/backyard/releases/download/v1.0.0/Backyard-Setup.exe)** · [Film with sound](https://github.com/RezAIT00/backyard/releases/download/v1.0.0/Backyard_Film.mp4)

![The back garden: a maple tree, the lawn in spots of sun and the blue house behind it](docs/pictures/home_garden.jpg)

Get out of the armchair, open the back door and walk. Backyard is a quiet first-person walk through a small American town in spring, made in Unreal Engine 5.8. It grew out of [Backyard POV](https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov), a one-minute film rendered in Blender, and the goal was a game that looks like that film.

There are no tasks and no enemies. You walk, run, open doors, sit down, pick things up and listen. There are two places:

- **Home:** the house, its garden, Linden Street and the house across the street
- **The store:** the grocer's shop and the part of Main Street around it

| | |
| --- | --- |
| ![Linden Street: a house with a red bench and a red bicycle at the fence](docs/pictures/home_street.jpg) | ![Greengage, the grocer on Main Street, seen from across the road](docs/pictures/store_front.jpg) |
| ![Inside the store: full shelves, a soda sign and the fridges at the back](docs/pictures/store_inside.jpg) | ![The back garden with the maple tree](docs/pictures/home_garden.jpg) |

## Install

1. Download **[Backyard-Setup.exe](https://github.com/RezAIT00/backyard/releases/download/v1.0.0/Backyard-Setup.exe)** (4 MB) and open it.
2. Choose a folder and click **Install**. Setup downloads the game (13 GB), checks it and puts it in the Start menu.

You can stop at any time. The next time you open Setup, it goes on where it stopped. You need 15.4 GB of free space while it installs and 13 GB afterwards. To remove the game, use **Installed apps** in the Windows settings.

- **"Windows protected your PC"** appears because Setup is not signed. Click **More info**, then **Run anyway**.
- **`VCRUNTIME140.dll` or `MSVCP140.dll` is missing:** install the [Visual C++ runtime from Microsoft](https://aka.ms/vs/17/release/vc_redist.x64.exe).
- **The first start** takes longer, because the picture is prepared for your graphics card.

<details>
<summary>Install by hand instead</summary>

Download all seven `Backyard-Windows` ZIP files from the [release](https://github.com/RezAIT00/backyard/releases/tag/v1.0.0) and extract every one into the **same folder**. Then open `Backyard.exe`. The checksums are in `SHA256.txt`.

</details>

**You need a strong PC:** 64-bit Windows, DirectX 12 and a graphics card with about **15 GB of free memory**. The game has only been run on one PC so far (Windows 11, GeForce RTX 5090, 64 GB of memory). There it runs at about 72 to 77 pictures a second in 2560 × 1440 at the best quality. If it is too slow, open Settings and lower **Picture quality**, or set **Sharpness** to Automatic or 67 %.

## Controls

| Action | Keyboard and mouse | Gamepad |
| --- | --- | --- |
| Walk, look | WASD, mouse or arrow keys | Left stick, right stick |
| Run | Shift | Right trigger |
| Open, sit, pick up | E or left click | A |
| Crouch, hop | C or Ctrl, Space | B, Y |
| Places | M | Back |
| Menu | Esc | Start |
| Back to the path | Hold R | Hold left bumper |

At the east end of Linden Street, press E to walk on to Main Street. At the east end of Main Street, E takes you back. Changing the place takes about 15 seconds.

## Known faults

The game was built and tested by AI agents and has hardly been played by people yet, so please [report what you find](https://github.com/RezAIT00/backyard/issues).

- The kitchen window can flash for a moment as you walk past.
- Two thin dark slits are visible in the lawn by the bank on Main Street, and some paving stones have pale streaks.
- Two shops on Main Street have an OPEN sign, but you cannot go in.
- The church bell sounds too much like a horn, and a few birds repeat.
- The graphics driver stopped once in more than 60 starts of this version, in an automatic test. If that happens, start the game again.

## Source

This repository holds what was written for the game:

- [unreal/Backyard/Source](unreal/Backyard/Source): the game in C++ (walking, doors, sitting, sound of steps, menus, changing places)
- [world/src](world/src): Python scripts that build the houses, plants, streets, shops, light and sounds, one folder per area
- [world](world): the map ([plan.py](world/plan.py)) and the data for doors, lamps, sounds and things you can use, as JSON
- [unreal/tools](unreal/tools): scripts that bring everything into Unreal, pack the game and test it
- [setup](setup): the script of the installer, for [Inno Setup](https://jrsoftware.org/isinfo.php)
- [unreal/Backyard/Config](unreal/Backyard/Config) and [Backyard.uproject](unreal/Backyard/Backyard.uproject): the settings for Unreal Engine 5.8

The scripts also cover a creek, a mill road and the rest of a one-mile loop through the town. Those parts are not finished and not in the game.

**You cannot build the playable game from this repository alone.** Models, textures and sound files are not here. Some of them, such as the Megascans, may be shared inside a finished game but not as loose files. To play, use the download above. The scripts expect the project in `C:/Backyard` and the free source files listed in the credits.

## Credits

The game was built with AI agents. Models, scans, pictures and recordings by other people are listed with author, source and licence in [docs/CREDITS.md](docs/CREDITS.md), which is also in the download.

- Models from Sketchfab under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed for the game
- Models, textures and skies from [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com), CC0
- Quixel Megascans under the Fab Standard licence
- Sounds made from CC0 recordings on [Freesound](https://freesound.org)

Backyard uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal® Engine, Copyright 1998 – 2026, Epic Games, Inc. All rights reserved.
