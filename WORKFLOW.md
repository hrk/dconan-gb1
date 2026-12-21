# Translating a Game Boy game with Python: a worked example

This document describes, step by step, how the English patch for **名探偵コナン 地下遊園地殺人事件**
(*Detective Conan: The Underground Amusement Park Murder Case*, Game Boy / Super Game Boy, MBC1, 256 KB)
was produced, using only open-source Linux tools and our own Python scripts. It is written for teams
who want to do the same for another game. Most of the *method* is game independent; the addresses,
codes and quirks listed here are specific to this ROM and are given as worked examples.

Nothing in this repository contains the ROM. You need your own legally obtained copy of the original game.
Only the **IPS patch** and the **sources** are distributed.

```
original ROM (Japanese)  +  translation/*.txt  +  python sources  ->  conan_en.gb  +  conan_en.ips
```

Contents

1. [Tools and conventions](#1-tools-and-conventions)
2. [Phase 1: understand the text system](#2-phase-1-understand-the-text-system)
3. [Phase 2: extract and re-insert the script (streams)](#3-phase-2-extract-and-re-insert-the-script)
4. [Phase 3: the font table](#4-phase-3-the-font-table)
5. [Phase 4: the translation format and the limits](#5-phase-4-the-translation-format-and-limits)
6. [Phase 5: non-dialogue text](#6-phase-5-non-dialogue-text-menus-names-ranks)
7. [Phase 6: dakuten / handakuten marks baked into tiles](#7-phase-6-dakuten--handakuten-marks-baked-into-tiles)
8. [Phase 7: building the ROM and the IPS patch](#8-phase-7-building-the-rom-and-the-ips-patch)
9. [Phase 8: testing, coverage and the playtest loop](#9-phase-8-testing-coverage-and-the-playtest-loop)
10. [Reference: files](#10-reference-files)
11. [Reference: ROM facts of this game](#11-reference-rom-facts-of-this-game)
12. [Lessons learned / pitfalls](#12-lessons-learned--pitfalls)
13. [What is not done yet](#13-what-is-not-done-yet)

---

## 1. Tools and conventions

| Need | What we used |
|---|---|
| Language | Python 3 (stdlib only for the core tools; Pillow for images) |
| Emulator for testing | **PyBoy** 2.x (headless, `window="null"`), driven from Python |
| Disassembler | our own `gbdis.py` (SM83 / Game Boy CPU) |
| Tracing emulator | our own `sm83.py` (VRAM/WRAM write logs, PC hooks) |
| Patch format | IPS, written by `build_patch.py` |

Conventions:

* **File offsets vs. bank addresses.** A ROM address `bank:addr` (addr in `0x4000-0x7FFF`) is the file offset
  `bank*0x4000 + (addr-0x4000)`. Every address in this document is a *file offset* unless written `bank:addr`.
* `export CONAN_ROM=/path/to/original.gb` tells the tools where the original ROM is (default `./conan.gb`).
  The tools always read the **original** ROM and build the translated one from it, never the other way round.
* Everything is **reproducible**: the build is `translation/*.txt` + sources -> ROM. No hand-edited binaries.

Typical working loop:

```
edit translation/sNN.txt  ->  python3 build_patch.py  ->  play conan_en.gb in PyBoy / dualPyBoy.py  ->  notes in open_points.md
```

---

## 2. Phase 1: understand the text system

Goal: find out how the game stores and prints text. This is the part that cannot be automated; it is
detective work with a disassembler, a tracing emulator and screenshots. Order that worked:

### 2.1 Find the font and the character table

1. Run the game in PyBoy and dump VRAM (`pb.memory[0x8000:0x9800]`) while text is on screen
   (`menu_tiles.py`, `marks.py` do this for menus). The font appears as 2 bits-per-pixel 8x8 tiles
   (16 bytes each).
2. Search the ROM for those exact 16-byte tiles (`ROM.find(tile)`). The font was in bank 15 at
   `bank15:0x7529` (file `0x3F529`). Rendering that area as an image gives you the glyph order.
3. A text code is not a tile index directly: the game uses a lookup table **code -> glyph index** at file
   `0x26AF` (1 byte per code). Glyph address = `0x3F529 + 16 * R[0x26AF + code]`. (Find it by tracing which ROM
   bytes the "print character" routine reads; see 2.3.)
4. Write the table down as `chartab.py`. Here: `00` space, `10-19` digits, `1A-33` A-Z, `34-65` hiragana,
   `66-7E` voiced hiragana (precomposed glyphs), `7F-C9` katakana, `CA-CF` punctuation (`！ ？ 。 ー … ＋`),
   `D0-D9` small kana, `DB/DC` brackets.
   Technique: take a known dialogue screen, find the bytes of that message, and match them with the
   screenshot; extend the table from there (`scan_text.py` helps by listing runs of kana codes in the ROM).

### 2.2 Find the message format

Messages are sequences of **lines**: `[0x80+n][n glyph codes][terminator]`.

| Terminator | Meaning |
|---|---|
| `01` | newline |
| `0C` | wait for a button, then clear the page |
| `0D` | end of message |
| `07` | insert a *number* here (line continues on the same row) |
| `08` | insert a *name* here (line continues on the same row) |

plus control tags: `10 aa bb 11` (speaker portrait `aa`, expression `bb`), `12 xx`, and raw codes such as `0F xx`
that precede choice windows. We keep every control code verbatim and never interpret more than we must.
`script_io.tokenize()` splits a message into `line / tag / c12 / raw` tokens **losslessly** (`detokenize` inverts it).

### 2.3 Trace the engine

The most useful technique is hooking the emulator rather than reading code cold:

* `sm83.py` runs the ROM headlessly and can log every write to VRAM with the PC that did it. Taking the PC of
  the routine that writes font tiles to VRAM leads you straight to the glyph loader (`0x0341`), then to the
  glyph-queue builder, the print-char routine (`0x214F`) and the decompressor (`0x1A63`).
* `gbdis.py rom.gb <bank> <addr> <len>` disassembles from there.
* PyBoy's `hook_register(bank, addr, callback)` is used for later experiments (`hooktest*.py`,
  `scenehook.py`, `polltest.py`).

Findings that matter for translation:

* The decompressed message lands in a **128-byte window** at RAM `$DD00`: **a message must be <= 128 bytes** (129 breaks it).
  Verified in-game by making longer and longer test messages (`t_font.py`).
* A text box shows **12 glyphs per row, 3 rows per page**.

### 2.4 The compression (LZSS)

Script data is LZSS-compressed (`lzss.py`, matching the game's decoder at `0x1A63`):

* ring buffer **2048 bytes**, **pre-filled with 0x20**, write pointer starts at **2030**;
* flag byte read LSB first; bit 1 = literal byte; bit 0 = 2-byte reference
  `pos = b0 | ((b1>>4)<<8)`, `len = (b1 & 0xF) + 3`.

Our first decoder assumed a 4096 ring buffer filled with zeros and mis-decoded about 14 bytes per stream.
**Lesson:** validate your decoder against bytes the *emulator* actually produced (RAM dump at `$DD00`), not against
what looks plausible.

---

## 3. Phase 2: extract and re-insert the script

### 3.1 Locate the streams

Script data is divided in **streams**. A stream is `[S: table size in bytes][S/2 little-endian words: cumulative
offsets of each message in the decompressed data][LZSS data]`.

* `findstreams.py` and `chain.py` brute-force the ROM: for every offset in banks 1-15, try to read a table that
  starts at 0 and increases, decompress, and check how many messages parse as valid dialogue. Chaining (the next
  stream starts where the previous one ends) finds the rest.
* The game itself finds streams through a **master table**: 37 entries of `(bank, addr_lo, addr_hi)` at file
  `0x1C613`. `script_io.stream_entries()` reads it. Streams live in banks 1, 2, 4, 5, 7, 8, 9.
  Result: **37 streams, 1565 messages, 57,008 bytes decompressed**.

### 3.2 Re-compress and relocate

English text rarely compresses like the original, so we do **not** try to fit in the old space:

1. `romtool.lzss_encode()` compresses with the same ring-buffer rules (it only references already-written data, so
   it never depends on the ring's initial fill). Ratio matches the original encoder to 99.9 %.
2. `romtool.build_stream()` produces `[size][offset table][LZSS]`.
3. `romtool.build_rom()` **expands the ROM to 512 KB** (header byte `0x148 = 04`), packs all re-encoded streams into the
   new banks 16-19 and **rewrites the master table** at `0x1C613` to point there.
4. `fix_header()` recomputes the header checksum (`0x14D`) and the global checksum (`0x14E-0x14F`).

Verify early with an **identity rebuild** (decode all streams, re-encode, relocate, change nothing): all test screens
must stay pixel-identical. We checked 30 screens. Only then start changing text.

`poc_build.py` is the first proof of concept (one message replaced, literal-only "compression"); it is obsolete but shows
the minimum viable pipeline in 40 lines.

### 3.3 Round-trip test

`python3 translate_tool.py` (no arguments) converts every message to the editable template format and back to bytes,
using the Japanese encoder, and reports mismatches. It must print `0 failures`; it proves the template format
loses no information.

---

## 4. Phase 3: the font table

The Japanese font has hiragana, katakana and a handful of Latin capitals. An English translation needs lowercase letters
and punctuation. Approach: **reuse glyph slots that the English text will never need**.

### 4.1 Where the new glyphs go

* Capitals A-Z (`1A-33`), digits (`10-19`), space and `！ ？ … ＋` already exist and are reused as they are.
* Hiragana codes `34-65` are not used by English text, so the **lowercase letters a-z overwrite codes `0x34-0x4D`** and
  the punctuation `, . ' " : ; - ( ) / &` overwrites codes `0x4E-0x58`.
* For these codes the glyph index equals the code (`R[0x26AF+code] == code`), so patching the font tile at
  `0x3F529 + 16*code` is enough; the code table does not need to change.
* If a game maps codes to glyphs in another way, patch the *table* instead of the tiles.

### 4.2 Drawing glyphs: `fonttool.py`

Glyphs are drawn as ASCII art, 6 columns wide (the original capitals use tile columns 1-6, leaving a 1-pixel gap each
side), 8 rows:

```python
'a': G(E, E, ".####.", "....##", ".#####", "##..##", ".#####"),
```

* `#` = black, `.` = white. Short rows are padded with blank rows at the bottom; descenders (g, j, p, q, y) use rows 7-8.
* `tile_bytes()` converts rows to the Game Boy 2bpp format (two bytes per row; we set both bit planes so each pixel is colour 3).
* `CODES` maps each English character to its code (a-z -> `0x34..`, punctuation -> `0x4E..`, plus the pre-existing codes).
  `encode(text)` converts a string; it raises `KeyError` on unsupported characters, which the build reports.
* `apply_font(R)` writes the tiles into the ROM image.
* `render_text(R, lines)` draws strings through the **ROM's own code->glyph table and tiles**, so you can see the
  result without launching the emulator.

### 4.3 Procedure to adapt the font in another game

1. Identify free glyph slots (kana you don't need in your language).
2. Decide the glyph cell: on this game 6x8 of an 8x8 tile for proportional-looking text in a monospaced box.
3. Draw the glyphs; run `render_text()` and check kerning/legibility; check descenders are not cut off.
4. Run an in-game test message with a pangram (`t_font.py` produces `font_test.gb`). Look at it on a real Game Boy palette
   (screenshots from PyBoy are enough; SGB palettes may change contrast).
5. Make `encode()` the **only** way text becomes bytes, so a missing glyph is a build error, not a visual bug.

---

## 5. Phase 4: the translation format and limits

### 5.1 One text file per stream

`translation/sNN.txt`:

```
--- S02.M004 ---
# JP | みつけた！
{T:00,00}               <- control line, kept verbatim: speaker portrait
I got it!               <- English line (terminator 01 inserted automatically)
The culprit
is...
{R:00}                  <- raw control byte
```

| Token | Meaning |
|---|---|
| plain text | one 12-glyph row |
| `{PAGE}` | page break: the previous line ends with `0C` |
| `{R:0C}` | a standalone `0C` byte between two lines (S13.M000/M006). Behaves exactly like `{PAGE}` (wait for button, clear box); max 3 lines each side |
| `<xx>` at line end | explicit terminator, e.g. `<00>`, `<07>`, `<08>`, `<0A>` |
| `{T:aa,bb}` | portrait tag `10 aa bb 11` |
| `{C:xx}` | `12 xx` |
| `{R:xx}` | raw byte |
| `{xx}` inside text | raw glyph/variable code |
| `# ...` | comment (the JP original is kept as `# JP |` comments for the reviewer) |
| `TODO` | untranslated: the original JP bytes are kept |

Terminator rules: next element is a line -> `01`; `{PAGE}` -> `0C`; end of message -> `0D`.
`translate_tool.py` (`parse_message`, `to_template`) implements the format and its inverse.

### 5.2 Writing translations

* A template with the JP text as comments and `TODO` lines is generated by `translate_tool.make_template_file()` /
  `tl_write.write_stream()`.
* We kept the translation of each stream as a **Python dict** in `tl_sNN.py` (`{message index: [lines]}`) and regenerated
  the `.txt` with `python3 tl_sNN.py`. Either approach is fine; the `.txt` files are what the builder reads.
  If you edit the `.txt` by hand, do not re-run the matching `tl_sNN.py` (it would overwrite your edits).
* `glossary.md` holds conventions: name order, honorifics, the tone of each speaker, portrait ids, place names.
  Agree on this **before** translating; changing a name afterwards means touching hundreds of lines.

### 5.3 Validation (the build refuses bad messages)

`translate_tool.check_message()` runs during `build_patch.py`:

* line <= **12 glyphs**
* page <= **3 lines** (a page is allowed more only if the original already had more, because of `07`/`08` inline inserts)
* message <= **128 bytes**
* every character encodable
* a comparison of control tokens between JP and EN (found 3 accidental mismatches; deliberate ones are in `open_points.md`)

`longlines.py` is a stand-alone lint for the 12-glyph limit.

### 5.4 Things we found only by playing

* `07` / `08` as a line terminator insert a number / a *name* **on the same screen row**: budget
  `prefix + inserted value + suffix <= 12`. English names are longer than Japanese ones; names were chosen to fit.
* `{R:0F}{R:02}`, `{R:0F}{R:03}`... before a few lines open choice windows; the order of such raw bytes must not change.
* The number of messages and their order **must never change** (the script refers to them by index).
  The number of pages may change freely.
* Portraits: the tag's first byte selects the character, the second the expression. A table was made by trying every
  combination (`t_tags.py` makes a contact sheet) and is in `glossary.md`.

---

## 6. Phase 5: non-dialogue text (menus, names, ranks)

Not everything is in the compressed streams. Menus, the command window, attraction names, the accusation list and
the results screen are plain length-prefixed strings in the ROM: `[0x80+n][n codes]`.

### 6.1 Finding them

* `scan_text.py` lists runs of valid text codes that decode as kana. Check each candidate on screen.
* For a screen you care about, dump VRAM + tilemap (`menu_tiles.py`) and compare with the ROM.
* Set an emulator **write hook** on the VRAM/WRAM destination and look at the source address.

### 6.2 Patching in place: `nondialogue.py`

Every entry is `(label, file_offset, n_original, english)`. The patcher:

1. checks that the byte at `offset` is `0x80 + n` (so a wrong address is reported, not silently written);
2. pads the English with spaces to **exactly the original length n** (no pointer, window width or cursor column changes);
3. writes the codes through `fonttool.encode()`.

If the English does not fit in n glyphs, shorten it (`PEOPLE`, `HORROR`, `STORY GAMES`...). In-place patching is
the cheapest option: only consider relocation when abbreviation is not acceptable.

### 6.3 Exceptions that needed more work

* **Name inserts (`<08>`)**: eight far pointers `(lo, hi, bank)` at `0x1C68B`; the bank-0 code at `0x1E96` reads
  `index*3 + 0x468B`. The strings were repacked from `0x1C6A3` and the pointers rewritten. Pointer table and
  strings are both verified before writing.
* **Results screen** (bank 6): the rank text is drawn through a 3-row x 7-cell **layout grid** per rank (21 bytes each,
  at `0x18425`). A byte `< 0x80` is the index of a character of the rank string; `>= 0x80` is a literal tile
  (`0x80` blank). The Japanese grids contained literal dakuten cells (`0x8B`), and their text did not suit English,
  so all five were rewritten (`RANK_LAYOUTS`). The rank is picked by comparing the clear time (`$C44F/$C450`)
  with four thresholds per attraction at `0x1848E`.

---

## 7. Phase 6: dakuten / handakuten marks baked into tiles

### 7.1 The symptom

After translating a menu, a small mark floats above some English letters (a `゛` or `゜` that has nothing to do
with them). The mark is in *graphics*, not in the text.

### 7.2 Why it happens

In kana, voiced sounds are written with a dakuten `゛` (か -> が) and `゜` for the p-row (は -> ぱ). The game draws some
labels on a decorative background (a scroll, a book page, a box). For labels containing a voiced kana, the artists did
not use a separate mark tile: they made **a variant of the background tile above the label with the mark painted in**.
When you replace the label by English, the tile variant is still selected by the tilemap and still has the mark.
(The font does the same thing: `66-7E` are precomposed voiced kana.)

### 7.3 Finding the tiles

1. Boot the screen in PyBoy; dump the **tilemap** (BG map at `0x9800`/`0x9C00` depending on LCDC bit 3) and **VRAM**
   (`marks.py`, `menu_tiles2.py`).
2. Locate the marked cell: it is the row above the text, at the column of the voiced kana.
3. Look up the tile id of that cell in VRAM, and **search the 16 bytes in the ROM** (`ROM.find(tile)`).
   Tiles not found verbatim are decompressed or composed at runtime; `menu_tiles2.py` prints that list.
4. Recognise the mark by its bit pattern. In the *last rows* of the 16-byte tile:
   * dakuten `゛` = `00 00 05 05 05 05 00 00`... i.e. bytes `0000050505050000`
   * handakuten `゜` = `0207050502070000`
5. Find the **plain sibling** of the tile (same graphics without the mark bytes) - usually a few tiles away in the same
   table (e.g. `...ffffff000000ff000000000000000000`).
6. Rule out sprites: `oam_dump.py` prints the OAM table. (They were not the cause.)

### 7.4 Patching

`nondialogue.TILE_PATCHES`: `(label, file_offset, expected_original_hex, replacement_hex)`. The builder compares the
current bytes with `expected_original_hex` before writing, so a wrong offset can never corrupt the ROM silently.

| Screen | Tiles (file offsets) | Note |
|---|---|---|
| Title menu scroll | `0x2ECD0`, `0x2F2F0` (dakuten), `0x2EDE0` (handakuten) | replaced by the unmarked banner tile |
| Password book page | `0x2EE20`, `0x2EE30` | |
| Config box | `0x3F5E9`, `0x3F5F9` | these are *font glyph slots* used as frame tiles |
| Results CODE label | `0x2CF20`, `0x2CF30` | |

Also check **literal cells in layouts** (the results grids above): any `0x8B` cell is a mark; replace it with a blank.

### 7.5 General recipe

> Screenshot shows a stray mark -> dump tilemap and VRAM -> find the cell -> find the tile in the ROM -> compare with its
> unmarked sibling -> patch with a verified replacement -> rebuild -> screenshot again.

Always screenshot **after** the patch (`menu_nav.py` on the translated ROM).

---

## 8. Phase 7: building the ROM and the IPS patch

```
export CONAN_ROM=conan.gb
python3 build_patch.py translation conan_en.gb conan_en.ips
```

What `build_patch.py` does, in order:

1. read the original ROM and decode all 37 streams (`script_io`);
2. read every `translation/sNN.txt`; for each message that is not `TODO` / control-only: parse, encode through
   `fonttool.CODES`, validate (12 glyphs, 3 lines, 128 bytes), replace the original message;
3. `romtool.build_rom()`: re-compress every stream, expand the ROM to 512 KB, place streams in banks 16+, repoint the
   master table;
4. `fonttool.apply_font()`: write the English glyphs;
5. `nondialogue.apply()`: menu/rank strings, tile patches, rank layouts, name table;
6. optional (`--speedhack`): `speedhack.apply()`, see 8.2;
7. `romtool.fix_header()`: header + global checksum;
8. write the ROM and a **IPS** patch (diff of original vs. new, with small gaps merged).

It prints `translated N / 1565 messages`, every validation error, every non-dialogue problem, and the banks and sizes used.
**A build with any `ERROR` line is not releasable.**

### 8.2 Optional text speed-up: `--speedhack`

```
python3 build_patch.py --speedhack          # writes conan_en_speedhack.gb / .ips, the plain files stay untouched
```

`speedhack.py` is based on the [third-party](https://www.romhacking.net/hacks/6405/) `dcgb1_speedhack.ips` (4 byte-level patches, each checked against the expected
original bytes). The text engine waits `$C2BB` frames per character: original HI/MID/LOW = 2/3/4 (default 3), with the hack
0/1/2 (default 1). The original IPS forgot the CONFIG-menu cursor placement (bank 0 `0x3020` compares the value with 2 and 3),
so the cursor would sit on the wrong option; `speedhack.py` also changes those two compares to 0 and 1. The header checksum
byte of the original IPS is not copied (`fix_header` recomputes it). Compatible with everything else: it touches no text,
font or graphics bytes. The `speedhack` variant is a separate patch; distribute it next to the normal one.

### 8.1 The IPS patch

* IPS has a 16 MB limit and no checksum, which is fine for a 512 KB ROM. The patch includes the ROM-size change
  (the header byte and the new banks).
* A record starting at offset `0x454F46` would be read as the `EOF` marker; `ips_make` shifts it by one byte.
* Apply with any IPS patcher (e.g. `flips`, `ips.py`) to **the original, unmodified 256 KB ROM**.
* Distribute **only the patch**.

---

### 7.6 Redrawing graphics: the title screen (`import_title.py`)

Same idea as the dakuten fix, for a whole picture. Findings for this game: the title is drawn from background tiles
(BG map `0x9800`, *signed* tile addressing because LCDC bit 4 is 0: ids >= 0x80 live at `0x8800`). The tile data is
one uncompressed block in bank 15, tile id N at file `0x3E839 + 16*N` (it ends where the font begins). The BG map is
not stored as a map: it is expanded from 2x2 metatiles (table in bank 8 at `0x20038`, expander at bank 0 `0x0A21`);
we found this by logging which routine writes the VRAM map cell (`sm83.py` write log) and then the WRAM buffer
behind it.

Workflow: (1) capture the exact 160x144 screen in the 4 DMG greys; (2) edit it in an image editor (indexed colour,
no scaling/anti-aliasing); (3) `python3 import_title.py edited.png conan.gb` cuts it into 8x8 cells, maps each to its
tile id and writes `title_tiles_data.py`; (4) the build applies it with verification of the original bytes.
If one tile id is shared by cells that now differ (here: tile 0x8D, used twice), the tool repoints that cell's
metatile-table byte to an existing tile with identical pixels (here the blank tile 0). It must not grab a "free"
id: ids 0x92-0x98 look unused in a screenshot but are the letters of the *blinking* PUSH START text, so check
every animation phase before treating a tile as free (our first version overwrote the P). After the build, render the title in the emulator and compare it with
the edited image pixel by pixel (it must differ in 0 pixels).

### 7.7 Screens drawn from a tile block plus a placement list (`screens.py`)

The three case title cards and the password screen are not text: they are pre-rendered tiles that a small
scripting layer places on the background. Method used to find out (reusable): load a save state in PyBoy, dump the
BG map and VRAM, find each VRAM tile in the ROM (tile data turned out to be uncompressed, one block per screen),
then convert the state to the tracing emulator (`st2sm.py`: copies VRAM/WRAM/OAM/HRAM/registers into `sm83.GB`)
and log which code writes the BG map and where its operands come from. Result: numbered 7-byte records
`[bank][h][w][BG address][source ptr]` drawn one every 17 frames (typewriter effect), source = row-major tile-id
arrays; the password screen uses a list `[address][count][ids...] FF`. English text only needs new tile graphics,
new ids and rewritten records; nothing in the game code changes.

The 8x16 glyphs for the cards are read from an external font file (`fonts/*.txt`, one letter per line, 32 bytes,
top tile first; path in `$CONAN_CARD_FONT`), so alternative fonts can be tried without touching the sources.

### 7.8 Map screens: labels in the shared map tile block (`maps.py`)

Found with two save states (one A press from the map screen) and the tracer.
1. The labels (B2F "ho-ru", B1F "kairou") are plain BG tiles, not text: `map_shot.py` / `map_dump.py` show the BG map
   (`0x9800`) and VRAM; tile ids 0x26-0x28 and 0x44-0x4B hold the kana pixels.
2. Find the tile bytes in the ROM (`bytes.find`): one uncompressed 77-tile block, id N at `0x32CF0 + 16*N`
   (bank 12; a tile-load record `[count][bank][src][dest]` at `0x1C048`, dest `0x9100`). `map_trace.py` shows the VRAM copy,
   `map_trace2.py` / `map_trace3.py` show who writes the map ids and where the map/metatile pointers are.
3. The maps are 10x9 metatile indices (bank 8: B2F `0x209CA`, B1F `0x20A24`, B3F `0x20A7E`; descriptors at `0x1C210`;
   metatile table `0x204E8`, 4 tile ids each; expander bank0 `0x0A21`). Expanding the three maps shows which tile ids each floor
   uses, and a third floor (B3F) with two more labels: vertical "nukemichi" (4 cells of 2 tiles) and "souko" (3 tiles).
4. `maps.py` clears only the old text zone of each tile region (walls are kept), writes the new pixel art (text variables
   `HALL`, `GALLERY`, ...: `#` black, `.` white, 7 rows) and checks the original bytes first. `check_maps.py` renders the three
   floors from the patched ROM (B3F is drawn by writing its expanded map into the BG map, it cannot be reached from the states).

### 7.9 The cipher puzzle of the final deduction (`cipher.py`)

The "type the answer" screen of S30 is a grid minigame, not a text-entry screen. Findings (traced in the original ROM):

1. Two posters, each a 2-row grid. Cell 8 of row 1 is `ED` (confirm); the `!` cell swaps the poster. Each A press appends the cell to a
   position record (`$C475`, 14 bytes) and, except for `!`/`ED`, its character code to a typed-text record (`$C48C`, shown in the message box).
2. Position byte = `0x80 if the poster shown AFTER the press is poster 1` | `row<<4` | `col` (0-based). After 14 presses (or on `ED`) the game
   compares the records with the tables at file 0x94AE (14 bytes) and 0x94BC (9 bytes). Immediates `14`/`9` stay unchanged.
3. Cell character codes: poster 1 at 0x949E, poster 2 at 0x948E (row 1 then row 2; `FF`=ED, `FE`=`!`, `00`=blank). The clue shown on screen
   is two digit tables (0x9275/0x9286, one byte per digit, 0 = space).
4. The grid is a map (bank 9, metatile table 0x253F9, 4 bytes per metatile). A cell is a metatile whose glyph tile (ROM 0x29CB0 + 16*(id-0x20))
   is the letter; each poster owns 10 glyph slots and any cell may point to any slot of its poster, so there is no dependence on the kana layout.
   Poster 2's ぼ/ダ/ド slots carry a dakuten tile in the metatile; `cipher.py` makes them plain.
5. `cipher.py` has the variables `POSTER1`, `POSTER2` (the letters of the cells; poster 1 = 7+5 cells, poster 2 = 4+7 cells, `!` is fixed) and
   `PATH` (letter, poster it is picked on). It computes the 14 positions, the digits and the tables, copies the letters from the game's
   capital-letter font into the glyph slots, and refuses posters that need more than 10 different letters. Run `python3 cipher.py` to see
   the solution and the clue. Current English: "FUN IS / HERE!" and "BOOK / TICKETS!", answer ITISOKUBO, clue `1626 2128 16 / 17 2612 1428 / 1326 1112`.
6. The clue digits also appear in the dialogue (`tl_s24.py` M33/M37, `tl_s25.py` M32) and the poster slogans in S24 M1/M2/M36/M39 and S25 M36/M37:
   change them together with the variables. `ci_test.py ROM tag` plays the solution from the user's save state on a ROM that differs from
   the original only in the cipher tables (state files only fit the original dialogue layout).

## 9. Phase 8: testing, coverage and the playtest loop

### 9.1 Automated checks

* `translate_tool.py` (self-test) - lossless round trip.
* `build_patch.py` - validation of every message.
* `fonttool.render_text` / `menus_preview` - quick look at text without emulation.
* `autoplay.py rom.gb prefix N` - presses A/Start/B at random for N frames and saves a contact sheet of every distinct
  screen: good for finding garbled text (untranslated messages look broken with the new font!).

### 9.2 Playtest with coverage: `dualPyBoy.py`

`python3 dualPyBoy.py original.gb translated.gb` runs both ROMs side by side with **the same input**, can detach the
translated one temporarily (keys `1`/`2`), turbo (`T`), mute (`M`), save/load both states (`S`/`L`).

**Coverage**: it hooks bank 0 `0x191C` (state 1 of the message loader; `$C2BA` = stream, `$C2B9` = message) and appends
`SnnMnnn` to `translation-coverage.txt` for each message the game requests, once per id, across runs.
`python3 coverage_report.py [--missing] [--stream N] [--show S24M003]` compares the log to the translation files.
Menus, names and ranks are not covered by this mechanism (they are not stream messages).

**Revision tracking**: keep a hand-written `translation-revised.txt` (one `SnnMnnn` per line, `#` comments allowed;
missing file = empty) with the messages you have already re-read and improved after playing. `coverage_report.py`
then shows, per stream, how many *seen* messages are revised and how many are still **to do**;
`--pending` lists the ids to revise (`--revised FILE` overrides the default path).

How to find such a hook in another game: trace the code that fetches a message by index (the script opcode that
"shows a message"), find the lowest-level function that every caller uses, and read the stream/message variables there.

### 9.3 Feedback

A shared `open_points.md` tracks every issue (`OPEN` / `DONE` / `LATER`, with the screen and the cause). Each playtest
report becomes an item; each fix is a rebuild + new patch.

---

## 10. Reference: files

### Core tools (needed to build the patch)

| File | Purpose |
|---|---|
| `build_patch.py` | **Main entry point.** Translation files -> validated, relocated, patched ROM + IPS (`--speedhack` for the faster-text variant). |
| `speedhack.py` | Optional faster-text patches (see 8.2). |
| `romtool.py` | LZSS encoder, stream packer, ROM expansion + repointing, header/global checksum. |
| `lzss.py` | LZSS decoder identical to the game's routine. |
| `script_io.py` | Reads the master stream table, decodes streams, lossless message tokenizer. |
| `chartab.py` | Character table: code -> Japanese glyph (for decoding and comments). |
| `translate_tool.py` | Editable text format <-> message bytes; `check_message()` validation; round-trip self-test. |
| `fonttool.py` | English glyph art, code assignment (`CODES`), `encode()`, `apply_font()`, `render_text()`. |
| `import_title.py` | Edited title screenshot -> tile patches (`title_tiles_data.py`, generated) for the title graphics. |
| `screens.py` | Case title cards + password screen: tile block, placement records, external 8x16 font. |
| `st2sm.py`, `shot_state.py`, `hh_dump.py`, `hh_run.py`, `check_screens.py`, `mock_cards.py` | Save-state tools: load a state in PyBoy / the tracer, dump maps, render previews. |
| `cipher.py`, `ci_test.py` | Cipher puzzle (posters, path, clue digits, glyph tiles); emulator test of the solution. `ci_*.py` = tracing scripts. |
| `maps.py`, `check_maps.py` | Map-screen room labels (B2F/B1F/B3F) as tile patches; render check. `map_shot.py`, `map_dump.py`, `map_tiles.py`, `map_trace*.py` = the tracing tools used to find them. |
| `nondialogue.py` | Menus, command window, names, ranks: in-place string patches, tile patches (dakuten), rank layouts, name table. |

### Translation sources

| File | Purpose |
|---|---|
| `translation/s00.txt ... s36.txt` | The editable translation, one file per stream (read by the build). |
| `tl_s00.py ... tl_s36.py` | The same translation as Python dicts; running one regenerates its `.txt`. |
| `tl_write.py` | Helper used by `tl_sNN.py` (writes a stream file with JP comments / TODO). |
| `glossary.md` | Naming, tone, portrait table, places. |
| `open_points.md` | Issue tracker for the translation. |

### Reverse-engineering tools

| File | Purpose |
|---|---|
| `sm83.py` | Tracing Game Boy emulator (VRAM/WRAM write logging, PC hooks); matched PyBoy bit-for-bit at 900 frames. |
| `gbdis.py` | SM83 disassembler: `python3 gbdis.py rom.gb <bank> <addr> <len>`. |
| `findstreams.py`, `chain.py` | Locate the compressed script streams by brute force. |
| `scan_text.py` | Find runs of kana text codes in the ROM (non-dialogue strings). |
| `drive.py` | Early check: reach the first dialogue in `sm83.py` and compare VRAM with PyBoy. |
| `poc_build.py` | First proof of concept (obsolete). |

### Test and probe scripts (PyBoy)

| File | Purpose |
|---|---|
| `dualPyBoy.py` | Original + translated ROM side by side, shared input, **coverage logging**, audio, save states. |
| `coverage_report.py` | Report on `translation-coverage.txt`. |
| `test_dual.py`, `test_gui_mock.py` | Tests of `dualPyBoy.py` (headless, mocked Tk). |
| `autoplay.py` | Button masher with contact sheet of distinct screens. |
| `t_font.py`, `t_tags.py` | Font test ROM; portrait tag contact sheet. |
| `longlines.py` | Lint for lines > 12 glyphs. |
| `menu_shots.py`, `menu_nav.py` | Screenshots of title / password / config screens. |
| `menu_tiles.py`, `menu_tiles2.py`, `marks.py`, `oam_dump.py` | Tilemap / VRAM / OAM dumps: used to find baked-in dakuten tiles. |
| `hooktest.py`, `hooktest2.py`, `hooktest3.py`, `polltest.py`, `scenehook.py` | Experiments that led to the message hook and the scene state machine. |
| `force_results.py`, `force_results2.py` | Attempts to force the results scene (did not work; need a real play-through). |

`NOTES.md` has the raw reverse-engineering notes; this file is the process description.

---

## 11. Reference: ROM facts of this game

| Item | Value |
|---|---|
| ROM | 256 KB, MBC1, no RAM; expanded to 512 KB (header `0x148 = 04`) |
| Font | 2bpp tiles, bank 15 `0x7529` (file `0x3F529`), code->glyph table at `0x26AF` |
| Master stream table | `0x1C613`, 37 x `(bank, lo, hi)` |
| Relocated streams | banks 16-19 |
| Message limits | 12 glyphs/row, 3 rows/page, 128 bytes/message |
| Message request hook | bank 0 `0x191C`; `$C2BA` stream, `$C2B9` message |
| Name table (`<08>`) | pointers `0x1C68B`, strings from `0x1C6A3` |
| Title/config/password strings | bank 3 table `0xF694` |
| Attraction names | pointer table `0xF70F` (strings `0xF729-0xF7A0`) |
| Command window | `0xCB27-0xCB64`, `0xD249`, `0xD54A`, `0xFE2D`; accusation names `0xD262` (8 bytes each) |
| Results strings | `0x183C2-0x18424`; layouts `0x18425` (5 x 21 bytes); thresholds `0x1848E` (10 bytes per attraction, 4 x 16-bit LE) |
| Results scene | `$C442 = 3`, `$C440 = 20`; attraction `$C443`; time `$C44F/$C450` |

---

## 12. Lessons learned / pitfalls

* **Validate against the emulator**, not against what the data looks like. (The LZSS decoder was wrong for weeks in
  one detail and "almost worked".)
* **Do an identity rebuild first** (decode -> encode -> relocate, change nothing) and compare screens.
* **Every write is verified**: headers of strings, original bytes of tiles, original pointers. A wrong address becomes
  an error message, not a corrupted ROM.
* **Fixed-length in-place patches** avoid whole classes of bugs (pointers, widths, cursor positions).
* **Never change the number or the order of messages.** Pages and lines may change.
* **Untranslated text looks like garbage after the font change** (codes `34-58` are now Latin letters). Keep a
  coverage check and a `TODO` marker so that nothing is forgotten.
* A raw byte in the script may be a **command** (choice windows, name inserts). Keep unknown controls verbatim and compare
  control tokens between JP and EN in the build.
* **Visual leftovers (dakuten marks)** are in graphics, not text; look at the tilemap, not the string.
* PyBoy with `window="null"` has no audio device; play sound from your own code if you need it.
* Forcing a game state by writing RAM variables only works if the game is in a compatible mode; reaching a screen
  legitimately (with a save state) is more reliable.
* Keep the work reproducible: nobody should hand-edit `conan_en.gb`.

---

## 13. What is not done yet

* The credits (bank 2) are still Japanese.
* Poster cipher puzzle (P1/P1b): the answer in the Japanese version has to be confirmed.
* **Graphics with baked-in Japanese**: the title banner/subtitle are done (7.6); still open: the Japanese logo, map room labels, attraction signs. They are bitmaps; translating them
  means redrawing tiles (and, where space is short, repacking tile sets). Procedure: find the tiles as in section 7.3,
  redraw them in the same 4-colour palette, patch with verified replacements.
* Results screen: rewritten layouts need a check on screen (open point M7).
* Playtest feedback on the menus (M1-M10 in `open_points.md`).


### 7.10 THINK-screen titles hold 15 glyphs
Messages made of `{R:01}` + one line ended by `<00>` (S03.M000-2, S18.M000-2, S26.M008-10) are the reasoning titles drawn above the dialogue box.
They are as wide as the Japanese maximum, 15 glyphs, so `translate_tool.check_message` allows 15 for them (12 everywhere else).
Earlier, a title over 12 was rejected by the build ("line of 15 glyphs > 12"), the message silently stayed Japanese, and the English font then drew it as garbage.
Verified on S18.M002 ("Owner knew too?", exactly 15, fits the box edge to edge) with the state `THINK_15_chars_get_garbage_text`.


### 7.11 ACCUSE screen button
The 'やめる' button of the ACCUSE screen is not text but a baked 32x16 picture (8 tiles at ROM 0x34210). It is therefore patched in `nondialogue.py`
as eight `TILE_PATCHES` entries ('accuse button n/8'). They draw "ESC" with the main-font glyph tiles of E, S, C (same letters as the 'ACCUSE' title).
To change the word, regenerate the eight entries: blank rows 5-12 / columns 1-30 of the decoded 32x16 picture and copy the glyph tiles at 8 px pitch.
