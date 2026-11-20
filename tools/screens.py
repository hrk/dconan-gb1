#!/usr/bin/env python3
"""Graphic screens with baked-in Japanese: the case title cards (Horror House / Giant Maze / Jet Coaster)
and the password screen ("CODE", question, YES / NO).

Case cards
  * All three cards use one 72-tile text block (VRAM ids 0x80-0xC7, ROM 0x2FB10, 16 bytes/tile).
  * Each card is drawn by numbered 7-byte records in bank 7 (0x1C4C1 + 7*(n-1)):
        [bank][height][width][BG address lo][hi][source ptr lo][hi]
    the source is a row-major array of tile ids (bank 7, 0x566A..0x56B9, rewritten here).
    The scene script draws record n, waits 17 frames, draws the next one (typewriter effect):
        Horror House 9-14, Giant Maze 19-22, Jet Coaster 23-30, shared "MURDER CASE" 15-18.
  * English letters are 8x16 (two tiles).  The glyphs are NOT in this file: they are read from an external
    font file (default fonts/serif8x16_bold_onblack_gb2bpp.txt, or $CONAN_CARD_FONT) so other fonts can be tried.
    Font file format: one line per letter  "A: $FF, $FF, ..."  = 32 bytes = 16 rows x (lo, hi) plane bytes,
    top tile first; ';' lines are comments.

Password screen
  * Text tiles 0x80-0x9A at ROM 0x2F300; placement list in bank 6 at 0x1819E:
        [BG-buffer address lo][hi][count][tile ids...] ... FF      (buffer base 0xD000, 32 columns)
  * Letters are the game's 8x8 font, inverted (light on dark).  The selection cursor (tile 0x92) stays at
    columns 6 / 10 of row 16, so YES sits in columns 7-9 and NO in columns 11-12.
"""
import os
import re
from fonttool import GLYPHS, CODES, tile_bytes, FONT_BANK15_OFF

DEFAULT_FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'serif8x16_bold_onblack_gb2bpp.txt')

# ---------------- external 8x16 font ----------------
def load_font8x16(path):
    """-> {char: (top16bytes, bottom16bytes)}"""
    out = {}
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith(';') or ':' not in line:
            continue
        ch, data = line.split(':', 1)
        vals = [int(x.strip().lstrip('$'), 16) for x in data.split(',') if x.strip()]
        if len(vals) != 32:
            raise ValueError('%s: glyph %r has %d bytes, expected 32' % (path, ch.strip(), len(vals)))
        out[ch.strip()] = (bytes(vals[:16]), bytes(vals[16:]))
    return out

# ---------------- case cards ----------------
CARD_TILE_BASE = 0x2FB10          # ROM offset of VRAM tile id 0x80
CARD_FIRST_ID = 0x80
CARD_TILE_COUNT = 0x48
REC_BASE = 0x1C4C1                # record n at REC_BASE + 7*(n-1)
ARR_BASE, ARR_END = 0x1D66A, 0x1D6BA     # id arrays used only by records 9-30 (checked below)
ARR_PTR_BASE = 0x566A             # same area as seen from bank 7 (0x4000-based)
BLANK = 0x01                      # black filler tile
L1_ROW, L2_ROW, L3_ROW = 7, 10, 13
FIRST_COL, WIDTH = 4, 12          # inside of the arch: columns 4..15

def _start(n):
    return FIRST_COL + (WIDTH - n) // 2

# (record number, text chunk, row, column)
CARDS = [
 # Horror House
 (9, 'HO', L1_ROW, _start(6)), (10, 'RR', L1_ROW, _start(6) + 2), (11, 'OR', L1_ROW, _start(6) + 4),
 (12, 'HO', L2_ROW, _start(5)), (13, 'US', L2_ROW, _start(5) + 2), (14, 'E', L2_ROW, _start(5) + 4),
 # shared third line "MURDER CASE", needs a +1 to detach from left archway
 (15, 'MUR', L3_ROW, _start(11) + 1), (16, 'DER', L3_ROW, _start(11) + 3 + 1),
 (17, ' CA', L3_ROW, _start(11) + 6 + 1), (18, 'SE', L3_ROW, _start(11) + 9 + 1),
 # Giant Maze
 (19, 'GIA', L1_ROW, _start(5)), (20, 'NT', L1_ROW, _start(5) + 3),
 (21, 'MA', L2_ROW, _start(4)), (22, 'ZE', L2_ROW, _start(4) + 2),
 # Jet Coaster
 (23, 'J', L1_ROW, _start(3)), (24, 'E', L1_ROW, _start(3) + 1), (25, 'T', L1_ROW, _start(3) + 2),
 (26, 'C', L2_ROW, _start(7)), (27, 'OA', L2_ROW, _start(7) + 1), (28, 'ST', L2_ROW, _start(7) + 3),
 (29, 'E', L2_ROW, _start(7) + 5), (30, 'R', L2_ROW, _start(7) + 6),
]


def apply_cards(R, font_path=None, verbose=False):
    problems = []
    path = font_path or os.environ.get('CONAN_CARD_FONT') or DEFAULT_FONT
    try:
        font = load_font8x16(path)
    except (OSError, ValueError) as ex:
        return ['case cards: cannot read font %s: %s' % (path, ex)]
    letters = sorted({c for _, t, _, _ in CARDS for c in t if c != ' '})
    missing = [c for c in letters if c not in font]
    if missing:
        return ['case cards: font %s has no glyph for %s' % (os.path.basename(path), ' '.join(missing))]
    if 2 * len(letters) > CARD_TILE_COUNT:
        return ['case cards: %d letters need %d tiles, only %d available' % (len(letters), 2 * len(letters), CARD_TILE_COUNT)]
    tid = {c: CARD_FIRST_ID + 2 * i for i, c in enumerate(letters)}       # top tile id; bottom = +1
    for c in letters:
        for k in (0, 1):
            o = CARD_TILE_BASE + 16 * (tid[c] + k - CARD_FIRST_ID)
            R[o:o + 16] = font[c][k]
    # every record that points into the array area must be one of ours
    ours = {n for n, _, _, _ in CARDS}
    for n in range(1, 60):
        o = REC_BASE + 7 * (n - 1)
        src = R[o + 5] | R[o + 6] << 8
        if n not in ours and ARR_PTR_BASE <= src < ARR_PTR_BASE + (ARR_END - ARR_BASE) and R[o] == 7:
            problems.append('record %d (not ours) points into the id-array area' % n)
    if problems:
        return problems
    # id arrays
    arrays, blob = {}, bytearray()
    def place(ids):
        ids = bytes(ids)
        i = bytes(blob).find(ids)
        if i < 0:
            i = len(blob); blob.extend(ids)
        return i
    recs = []
    for n, text, row, col in CARDS:
        top = [tid[c] if c != ' ' else BLANK for c in text]
        bot = [tid[c] + 1 if c != ' ' else BLANK for c in text]
        off = place(top + bot)
        recs.append((n, len(text), row, col, off))
    if len(blob) > ARR_END - ARR_BASE:
        return ['case cards: id arrays need %d bytes, %d available' % (len(blob), ARR_END - ARR_BASE)]
    R[ARR_BASE:ARR_END] = bytes(blob).ljust(ARR_END - ARR_BASE, b'\x01')
    for n, w, row, col, off in recs:
        addr = 0x9800 + row * 32 + col
        src = ARR_PTR_BASE + off
        o = REC_BASE + 7 * (n - 1)
        if R[o] != 7 or R[o + 1] not in (1, 2):
            problems.append('record %d at %05X unexpected %s' % (n, o, R[o:o + 7].hex())); continue
        R[o:o + 7] = bytes([7, 2, w, addr & 0xFF, addr >> 8, src & 0xFF, src >> 8])
    if verbose:
        print('  cards: %d letters, %d tiles, %d id bytes, font %s' % (len(letters), 2 * len(letters), len(blob), os.path.basename(path)))
    return problems


# ---------------- password screen ----------------
PW_TILE_BASE = 0x2F300            # ROM offset of VRAM tile id 0x80
PW_LIST = 0x1819E
PW_LIST_END = 0x181EC             # first byte after the terminating FF
PW_ORIG_FIRST = bytes.fromhex('a7d00190abd00191c7d00580818283')
PW_TEXT = [  # (address, text; '@' = the cursor tile 0x92)
 (0xD0C8, 'CODE'),
 (0xD1C5, 'MINIGAMES?'),
 (0xD206, '@YES'),
 (0xD20B, 'NO'),
]
PW_FIRST_ID = 0x80
PW_MAX_ID = 0x91                  # 0x92 = cursor, 0x93-0x9A = scroll


def _ink_tile(R, ch):
    """8x8 glyph of the game font, inverted (light on dark), 16 bytes"""
    if ch in GLYPHS:
        t = tile_bytes(GLYPHS[ch])
    else:
        idx = R[0x26AF + CODES[ch]]
        o = FONT_BANK15_OFF + idx * 16
        t = bytes(R[o:o + 16])
    return bytes(b ^ 0xFF for b in t)


def apply_password(R, verbose=False):
    if bytes(R[PW_LIST:PW_LIST + len(PW_ORIG_FIRST)]) != PW_ORIG_FIRST:
        return ['password list at %05X unexpected %s' % (PW_LIST, R[PW_LIST:PW_LIST + 16].hex())]
    # parse the original list, keep the scroll / frame records (ids >= 0x93)
    keep, p = [], PW_LIST
    while R[p] != 0xFF:
        n = R[p + 2]; rec = bytes(R[p:p + 3 + n])
        if min(rec[3:]) >= 0x93:
            keep.append(rec)
        p += 3 + n
    if p + 1 != PW_LIST_END:
        return ['password list ends at %05X, expected %05X' % (p + 1, PW_LIST_END)]
    chars = sorted({c for _, t in PW_TEXT for c in t if c not in ' @'})
    if PW_FIRST_ID + len(chars) - 1 > PW_MAX_ID:
        return ['password screen: %d letters do not fit in the free tiles' % len(chars)]
    tid = {c: PW_FIRST_ID + i for i, c in enumerate(chars)}
    tid[' '] = 0x01; tid['@'] = 0x92
    for c in chars:
        o = PW_TILE_BASE + 16 * (tid[c] - 0x80)
        R[o:o + 16] = _ink_tile(R, c)
    out = bytearray()
    for addr, text in PW_TEXT:
        out += bytes([addr & 0xFF, addr >> 8, len(text)]) + bytes(tid[c] for c in text)
    # the scroll records keep their positions; the text records go first (as in the original order)
    for rec in keep:
        out += rec
    out += b'\xff'
    if len(out) > PW_LIST_END - PW_LIST:
        return ['password list needs %d bytes, %d available' % (len(out), PW_LIST_END - PW_LIST)]
    R[PW_LIST:PW_LIST_END] = bytes(out).ljust(PW_LIST_END - PW_LIST, b'\xff')
    if verbose:
        print('  password screen: %d letters, list %d bytes' % (len(chars), len(out)))
    return []


def apply(R, font_path=None, verbose=False):
    return apply_cards(R, font_path, verbose) + apply_password(R, verbose)


if __name__ == '__main__':
    import sys
    R = bytearray(open(sys.argv[1] if len(sys.argv) > 1 else 'conan.gb', 'rb').read())
    print('problems:', apply(R, verbose=True) or 'none')
