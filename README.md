# Meitantei Conan: Chika Yuuenchi Satsujin Jiken — English Fan Translation Patch

[![Downloads](https://img.shields.io/github/downloads/hrk/dconan-gb1/total?label=downloads)](../../releases)

This is an unofficial English fan translation of **名探偵コナン 地下遊園地殺人事件** (*Meitantei Conan: Chika Yuuenchi Satsujin Jiken*, "Detective Conan: The Underground Amusement Park Murder Case"),
the very first Detective Conan video game, released on December 27th, 1996 for the Game Boy, with Super Game Boy support, by Bandai / Shogakukan.

I've been a longtime fan of the franchise, having started reading the manga in August 1998! This is a present to all worldwide fans!

![The original cartridge running on a Game Boy plus the translation running on its grand-nephew, a New Nintendo 2DS XL](dconan-gb1-en.jpg)

## Current status
The translation is **complete** and the game is **100% playable, start to end(s)**.

### Screenshots

![The title screen](screenshots/01_titlescreen.png)
![The opening menu](screenshots/02_menu.png)
![Everything starts from an invitation…](screenshots/03_intro.png)
![The not-so-useful map](screenshots/04_map.png)
![Translated case title screen](screenshots/05_doors.png)
![The ACCUSE screen. Who's the culprit?](screenshots/06_accuse.png)
![The soccer ball might really prove useful…](screenshots/07_soccerball.png)
![The results screen with the RANK (depends only on time)](screenshots/08_results.png)

## Project contents

The repository contains two IPS patches (also published under releases) plus all the Python tools and translation files the patches are built from, both to document the process involved and to allow for translations in different languages. You're free to fork the repository or get in touch with me!

**No ROM is included and none will ever be.** You need your own dump of the Japanese game.

### Patches
* `conan-gb1-en.ips`: IPS patch for the original Japanese ROM dump.
* `conan-gb1-en-speedhack.ips`: the same patch with [a faster text speed](https://www.romhacking.net/hacks/6405/). The original text speed hack comes from kerneloops and has been slightly revised.


### Required ROM

The IPS files must be patched against an official dump. In order to ascertain your dump is good, it has to match the following data:

* Size: 262144 bytes (256 KB), MBC1
* Header title: `DETECTIVE CONAN`
* CRC32: `3945BC0D`
* SHA-1: `2AB6749D2ABAF3FC3CB9317F64CEC78E0184FF6B`

The patched ROM is 512 KB (the game's text is moved into new banks to allow for more space). The patch makes the file bigger, which every common IPS patcher handles (Lunar IPS, Floating IPS, `flips`, and so on).
The header checksums are fixed by the patch.

[Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) is a valid online IPS patcher you can use without the need to install anything on your computer or smartphone.

### Applying

1. Check your ROM against the table above.
2. Apply `conan-gb1-en.ips` (or the speedhack version) with an IPS patcher. Keep a copy of the original.
3. Play on an emulator or flash cart.

### Compatibility
The translation was developed and playtested in a custom-wrapped **PyBoy** emulator, with everything working 100%. The same results were observed with **GameYob v0.5.2** (Nintendo DS), **mGBA** (New Nintendo 2DS XL) and **Pizza Boy C** (Android).

Other accurate Game Boy emulators should work but are untested.

Some test runs were made on **Jagoomba Color v0.5** (relevant as built into SuperFW firmware 0.24) on a Game Boy Advance SP. The whole Goomba family of emulators (original, Goomba Color, Jagoomba, miGoomba) has an issue with black screens, making the blackout scene and all the (bad) endings cover the dialogue. The game can still be played pressing A to move forward the story, but it's recommended you avoid this emulator.

## What is translated

* All dialogue: every story message in the 37 script streams (1544 of 1565 messages; the other 21 contain only control codes). Speaker names are Western order (Conan Edogawa, Shinichi Kudo, … check `glossary.md`).

* Of the 1544 story messages, after an initial *machine-translation*, 1544 (100%) were manually revised (`translation-revised.txt`) with 1480 (96.5%) encountered via many playthroughs (`translation-coverage.txt`). The remaining 54 messages I couldn't encounter in the playthroughs are either unreachable, dropped, random or generally messages I could not find a way to trigger. They've been translated and revised taking into account their likely context, and they're all documented in `translation-missing-coverage.txt`.

* An English font (letters, digits, punctuation) replacing the kana glyphs. Uppercase characters are kept from the original with lowercase and extra punctuation characters made to match the style.

* Menus and non-dialogue text: title menu, setup (text speed), password screen, command window, attraction and mini-game menus, accusation name list, results screen.

* Title screen banner and subtitle (redrawn graphics). The original, huge "名探偵コナン" logo is **voluntarily** kept as is.

* The map room labels (B1F "Gallery", B2F "Hall", and B3F "Passage"/"Storeroom").

* The cipher puzzle of the final deduction for the Jet Coaster case was redesigned for English (see below).

* The "ESC" button on the ACCUSE screen. ESC is used throughout the menus to "exit"/"go back".

### The cipher puzzle

The Japanese puzzle spells a sentence with kana positions on two posters, so it cannot be translated literally. The English version keeps the mechanism by editing the text of the posters and the numeric clue. No spoilers here, but the tools contain the full solution in `cipher.py`. Avoid looking unless stuck (hey hey…)

## Not done / known issues

* Everything is done!

* No issues!

* As mentioned above, playtesting covered 96.5% of the game dialogue. I couldn't reach some messages, but revised them nonetheless. If you see something that makes no sense, please open an issue and tell me **where it happens** (a save state or screenshot is ideal).

## AI assistance

This is my first ROM hacking project and I could not do it alone. At all. It was done with the help of an AI assistant (Anthropic's Claude). The AI wrote most of the Python tooling (text extraction, LZSS compression, patch builder, emulator test scripts), reverse-engineered the text engine and the puzzle with emulator traces, drafted the English script, and helped design the font and graphics changes.

I supplied the ROM, the save states and the pixel art, tested everything in the emulator and on real playthroughs, decided on tone and wording, and corrected the AI along the way.

The first draft of the script was entirely machine-written, then it was manually revised by me with multiple playthroughs in multiple emulators.

## Credits

* Translation, ROM hacking, Python tools: Claude (Anthropic)
* AI guidance, Python tools, Translation revision, playthrough, testing: [hrk](https://github.com/hrk)

* Original game © Bandai / Shogakukan / Gosho Aoyama. This is a non-commercial fan project and is not affiliated with or endorsed by them.

## Building the patch yourself

Requirements: Python 3, Pillow, and PyBoy 2.x (only for testing).

```
export CONAN_ROM=/path/to/original.gb        # the 256 KB Japanese ROM
python3 build_patch.py                       # -> conan_en.gb + conan_en.ips
python3 build_patch.py --speedhack           # -> conan_en_speedhack.gb / .ips
```

The build reads the **original** ROM and `translation/s00.txt` … `s36.txt`, then writes the ROM and the IPS. It refuses messages that break the limits
(message ≤ 128 bytes, ≤ 12 glyphs per line, ≤ 3 lines per page; the THINK titles allow 15 glyphs) and keeps the Japanese in place for those (will show up as "garbage" when played), printing an `ERROR` line.

Main files:

| File | Purpose |
|---|---|
| `translation/sNN.txt` | the script, one file per message stream (the text you edit) |
| `tl_sNN.py` | the source that generates each `sNN.txt` |
| `build_patch.py` | builds the ROM and IPS |
| `fonttool.py` | the English font and character codes |
| `translate_tool.py`, `script_io.py`, `lzss.py` | message parsing, limits, stream compression |
| `nondialogue.py` | menus and other fixed strings, tile patches |
| `screens.py`, `maps.py`, `import_title.py`, `cipher.py` | redrawn screens, map labels, title, cipher puzzle |
| `speedhack.py` | text speed option |
| `WORKFLOW.md` | the full technical write-up of how the game works and how the patch was made |
| `open_points.md` | ~~open questions and things to check~~ no more open points! |
| `glossary.md` | a detailed glossary of character names and all choices that were taken |

## Translating into another language

The tools were written so that other languages are mostly a matter of replacing text and, if needed, the font:

1. Copy `translation/` and edit the `.txt` files (or the `tl_sNN.py` sources). Each message shows the Japanese original in `# JP |` comment lines. Put your text under the header, and mark unfinished messages `TODO`.
2. Characters: `fonttool.py` defines which characters exist and their glyphs. The English lowercase letters reuse the hiragana glyph slots. For accented letters or another alphabet,
   draw the glyphs there and add the codes (section 4 of `WORKFLOW.md`). The number of distinct glyphs is limited by the game's font table.
3. Layout limits are fixed by the game: 12 glyphs per line, 3 lines per page. Menus have even tighter fixed widths, listed in `nondialogue.py` (each entry has its maximum).
4. Run `python3 build_patch.py translation_dir out.gb out.ips`. The build lists every message that is too long or uses an unsupported character.
5. Redraw the graphics in `import_title.py`, `screens.py`, `maps.py` and the cipher posters in `cipher.py` (the cipher needs sentences that fit the grid, and the tool solves and checks them for you).
6. Test with PyBoy (`dualPyBoy.py` runs the original and the patched ROM side by side with the same input).

`WORKFLOW.md` explains every step in detail, including how the text engine, the compression and the puzzle were found. It can also serve as a guide for other Game Boy games.

## License

The tools, scripts and translation text in this repository are released under the **MIT License** (see `LICENSE`). The IPS patch contains only our changes, no game data. The game itself is not covered by this license and remains the property of its rights holders.

## Feedback

Bug reports and corrections are welcome. Please include the scene, the message ID if you know it (the `S##.M###` tags in `translation/`), and what is wrong.
