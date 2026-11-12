# Conan GB (Chika Yuuenchi) - reverse-engineering notes

ROM: 256 KB, MBC1, no RAM. Header/global checksums valid.

## Text system
- Characters: 1 byte each, custom table (see chartab.py). 00=space, 10-19 digits, 1A-33 A-Z,
  34-65 hiragana, 66-7E voiced/semi-voiced hiragana (base glyph + dakuten composed by engine),
  7F-C9 katakana, CA-CF punctuation, D0-D9 small kana. Font = 2bpp 8x8 tiles in bank 15 @7529.
- code->glyph index table: ROM 0x26AF (1 byte per code). Glyph addr = bank15:0x7529 + 16*idx.
- Message = sequence of: [0x80+len][chars][terminator]  (terminator 01=newline, 0C=page wait,
  0D=end, other <0x10 rare), plus tags: 10 aa bb 11 (speaker/portrait), 12 xx.
- Decompressed output window at RAM $DD00 (128 bytes => HARD LIMIT: message <= 128 bytes, tested) by LZSS routine at 0x1A63..0x1B9F.
- LZSS (Okumura style): flag byte LSB first, bit=1 literal, bit=0 -> 2 bytes: pos=b0|((b1>>4)<<8),
  len=(b1&0xF)+3. Ring buffer is 2048 bytes at $C800-CFFF, PRE-FILLED WITH 0x20, write pointer starts
  at 2030. (v1 of the tools wrongly used 4096/zero-fill and mis-decoded ~14 bytes per stream.)
- Stream = [S: table size in bytes][S/2 LE words = cumulative decompressed offsets][LZSS data].
- Master stream index: 37 entries x (bank, addrLo, addrHi) at file offset 0x1C613.
- 37 streams, 1565 messages, 57,008 decompressed bytes. Banks 1,2,4,5,7,8,9.
- Glyph/tile upload queue: RAM $C19C, routine at 0x0341.

## Tools (python3, no deps beyond stdlib; PyBoy only used for cross-checking)
- sm83.py  : tracing emulator (bit-exact VRAM vs PyBoy at 900 frames), hooks + VRAM/WRAM write logs
- gbdis.py : SM83 disassembler  (python3 gbdis.py rom bank addr len)
- lzss.py  : decoder matching the game's routine
- script_io.py : stream loader, tokenizer (lossless), text <-> bytes

## Usage
    export CONAN_ROM=/path/to/original.gb      # default: ./conan.gb
    python3 sm83.py rom.gb 300                  # run 300 frames headless (timing check)
    python3 gbdis.py rom.gb 0 0x1A63 0x80         # disassemble bank 0 @1A63, 0x80 bytes
    python3 chain.py                            # discover/validate script streams
    python3 -c "from script_io import *; print(stream_entries())"
experiments/ holds the one-off tracing scripts used to find the glyph loader (0x0341),
glyph queue builder (0x05E0-0x06D0), print-char routine (0x214F) and LZSS decoder (0x1A63).
They expect the ROM as ./conan.gb and are kept as worked examples of the hook/trace workflow.

## Verified facts (in-game tests)
- Max line 12 glyphs, 3 lines per page, message <= 128 bytes (129 breaks: blank page, skips message).
- Streams can be relocated: ROM expanded to 512KB (hdr 0x148=04), streams in banks 16+, table at 0x1C613 repointed.
- Identity rebuild (all 37 streams recompressed with romtool.lzss_encode + relocated): 30/30 screens identical.
- Control codes seen: 0F xx, 16 xx, 12 xx, 13 xx, 10 aa bb 11 (tag), inline 07 (variable?). Preserved verbatim.
## New files
- romtool.py: lzss_encode (matches game ratio 99.9%), build_stream, build_rom (pack+repoint+checksums)

## Translation workflow (v3)
- translation/sNN.txt : one editable file per stream ('# JP |' comments + English lines; see translate_tool.py docstring)
- python3 build_patch.py translation conan_en.gb conan_en.ips  -> validates (12 glyphs/line, 3 lines/page, 128 B/msg),
  recompresses, relocates streams to banks 16+, applies the English font, fixes checksums, writes ROM + IPS.
- Untranslated (TODO) messages keep original JP bytes (they will look garbled once the English font is applied).
- fonttool.py: glyph art (ASCII) for a-z and punctuation; overwrites unused hiragana glyph slots 0x34-0x58.
- tl_write.py + tl_s00.py: example of writing a stream's translation from a Python dict.
- Codes DB/DC = ( ) (thought-bubble brackets) -- fixed in chartab.py.

## Line terminators with meaning (found while translating)
- <08> as a line terminator = insert a character NAME at that point (e.g. "But <08>" / "is dead"). Keep room for a
  name (JP names are <=4 kana; English up to ~7 letters is assumed -- verify in game).
- {R:0F}{R:02}/{R:03}/... precede choice prompts (" Yes"/" No way<0A>") and special windows; keep their order.
- Validator allows pages with more than 3 lines only if the original message already had that many.
- Portrait tag 7 = Genji Nobuhara (owner), 12 = mirror-room taunter (stream 1), 20 = detective badge icon.

## CORRECTION: terminators 07/08 (found in stream 7/8 review)
Line terminator 07 = insert a NUMBER, 08 = insert a NAME, inline: the next line continues on the SAME screen row
(that's why a 'page' can show 4+ JP lines but only 3 rows). A raw {R:01} forces the new row. Row budget:
prefix + value + suffix <= 12 glyphs. Raw {R:08}/{R:0E} bytes (top-level) also insert names.
build check: a control-token comparison (JP vs EN) caught 3 mismatches; intentional differences are listed in open_points.md.

## Non-dialogue text (nondialogue.py)
- Menu/attraction/command/rank strings are length-prefixed `[0x80+n][n codes]` in banks 3 and 6, same code table and font as dialogue. nondialogue.py rewrites them in place padded to the original length (header byte verified first).
- Title menu / config / password strings: bank 3 table @0xF694 (ptr, width, BG address); attraction strings: pointer table @0xF70F; command window strings inside bank 3 code area (0xCB27..0xCB64, 0xD54A, 0xD249, 0xFE2D).
- `<08>` NAME inserts: 8 far pointers (lo,hi,bank) at 0x1C68B, read by bank-0 code at 0x1E96 (index*3 + 0x468B); strings are `[0x80+n][chars]` with no terminator. Repacked from 0x1C6A3.
- Dakuten/handakuten marks over old kana labels are separate banner/box tile variants (menu scroll tiles 0x17/0x28, password page 0x13/0x14, config box = font glyphs 0x0C/0x0D); replaced by plain tiles.
- Map room labels (e.g. the B2F hall), title logo: baked graphics (later MVP).

## Coverage logging (dualPyBoy.py / coverage_report.py)
- Hook: bank 0, 0x191C = state 1 of the message loader (dispatcher 0x190E on $C2A5). Fires once per message request from any caller (script opcode at 0x3749, bank 2/3 menu code, ...). $C2BA = stream, $C2B9 = message. Verified 22/22 against the script-opcode hook and a per-frame poll; survives load_state.
- translation-coverage.txt: one `SnnMnnn` per line, appended, deduplicated across runs. `python3 coverage_report.py [--missing] [--stream N] [--show SnnMnnn]`.
- Not covered: non-stream text (menus, name table, ranks) and per-page display (a message counts when it is requested).
