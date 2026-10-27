# Conan GB (Chika Yuuenchi) - reverse-engineering notes

ROM: 256 KB, MBC1, no RAM. Header/global checksums valid.

## Text system
- Characters: 1 byte each, custom table (see chartab.py). 00=space, 10-19 digits, 1A-33 A-Z,
  34-65 hiragana, 66-7E voiced/semi-voiced hiragana (base glyph + dakuten composed by engine),
  7F-C9 katakana, CA-CF punctuation, D0-D9 small kana. Font = 2bpp 8x8 tiles in bank 15 @7529.
- code->glyph index table: ROM 0x26AF (1 byte per code). Glyph addr = bank15:0x7529 + 16*idx.
- Message = sequence of: [0x80+len][chars][terminator]  (terminator 01=newline, 0C=page wait,
  0D=end, other <0x10 rare), plus tags: 10 aa bb 11 (speaker/portrait), 12 xx.
- Decompressed into ring buffer at RAM $DD00 (128 bytes) by LZSS routine at 0x1A63..0x1B9F.
- LZSS: flag byte, bit=1 literal, bit=0 -> 2 bytes: pos=b0|((b1>>4)<<8), len=(b1&0xF)+3;
  4096-byte ring at $C800, write pointer starts at 4078.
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
