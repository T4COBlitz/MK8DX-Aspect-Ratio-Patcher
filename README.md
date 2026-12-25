# Mario Kart 8 Deluxe (v4.0.1) Aspect Ratio & UI Patcher

A Python CLI tool to generate custom aspect ratio patches (`exefs/4.0.1.pchtxt`) and adjusted UI layouts (`romfs/UI`) for **Mario Kart 8 Deluxe v4.0.1** (`0100152000022000`).

> **Pre-built Mod Packs:** Ready-to-use ZIP packages for common aspect ratios (`4:3`, `16:10`, `19.5:9`, `20:9`, `21:9`, `32:9`) are available on [GameBanana](https://gamebanana.com/mods/758996).

## Features
- **Automatic ExeFS Patch Generation:** Calculates exact ARM64 `MOVZ`/`MOVK` instructions for any target aspect ratio or resolution (`4.0.1.pchtxt`).
- **Adjusted UI (`romfs/UI`):** Scales menus, character/kart selection grids, dialog windows, Booster Course Pass catalog banners, amiibo & music player screens, and anchors 1P & split-screen race HUD elements to the outer edges across all 15 supported languages.
- **Default UI Mode (`--default-hud`):** Option to generate only the `exefs` aspect ratio patch for maximum compatibility with other UI mods.

## Requirements
- Python 3.10+
- `oead` (`pip install -r requirements.txt`)

## Folder Setup
Place your dumped `romfs/UI` directory from **Mario Kart 8 Deluxe v4.0.1** inside a `source/` folder next to `mk8dx_aspect_patcher.py`:

    .
    ├── mk8dx_aspect_patcher.py
    └── source/
        └── romfs/
            └── UI/
                ├── cmn/
                ├── EUde/
                ├── EUen/
                └── ...

## Usage Examples
- **Default (`19.5:9` -> `./19.5.9 [Adjusted UI] v4.0.1`):**
  `python3 mk8dx_aspect_patcher.py`
- **Custom aspect ratio or exact resolution:**
  `python3 mk8dx_aspect_patcher.py --aspect 21:9`
  `python3 mk8dx_aspect_patcher.py --width 3440 --height 1440`
- **ExeFS only (`[Default HUD]`):**
  `python3 mk8dx_aspect_patcher.py --aspect 21:9 --default-hud`
- **Custom source & destination paths:**
  `python3 mk8dx_aspect_patcher.py /path/to/source /path/to/output --aspect 32:9`

## Emulator & Console Setup
- **Emulators (Ryujinx / Eden / Citron / Sudachi):** Place the generated mod folder in your Mario Kart 8 Deluxe mods directory and set the emulator's **Aspect Ratio** setting to **"Stretch to Window"**.
- **Peanuts Native (Android):** Place the generated mod folder in your title's mod directory, trigger a recompile/rebuild, and set the display setting to **"Fill Screen"**.
- **Nintendo Switch (Atmosphère):** Copy the generated `exefs` (and `romfs`) folders into `sdmc:/atmosphere/contents/0100152000022000/`.

## Credits
- Original v3.0.5 ExeFS offsets & structure by **Fl4sh9174**
