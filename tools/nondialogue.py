#!/usr/bin/env python3
"""Non-dialogue text: menus, command window, accusation names, name inserts, result screen.

Every entry is an in-place patch of a length-prefixed string  [0x80+n][n glyph codes]  in the
ORIGINAL ROM.  English text is padded with spaces to the original length n, so no pointer, window
width or cursor column changes.  Each patch checks the original header byte before writing.

Entries: (label, file_offset, n_original, english_text)
"""
from fonttool import encode

PATCHES = [
 # ---- title menu / config / password screen (bank 3, table @0xF694: ptr,width,BG addr) ----
 ('menu: GAME START',      0xF6C6, 7,  'START'),
 ('menu: PASSWORD',        0xF6CF, 5,  'CODE'),
 ('menu: CONFIG',          0xF6D6, 5,  'SETUP'),
 ('config: MESSAGE SPEED', 0xF6DD, 10, 'TEXT SPEED'),
 ('config: fast',          0xF6E9, 3,  '>>>'),
 ('config: normal',        0xF6EE, 3,  '>>'),
 ('config: slow',          0xF6F3, 3,  '>'),
 ('password: title',       0xF6F8, 12, ' ENTER CODE '),
 ('password: cancel',      0xF70A, 3,  'ESC'),
 # ---- attraction / mini-game select (bank 3, pointer table @0xF70F) ----
 ('att: horror house',     0xF729, 6,  'HORROR'),
 ('att: coaster',          0xF731, 9,  'COASTER'),
 ('att: giant maze',       0xF73C, 7,  'MAZE'),
 ('att: story/mini game',  0xF74E, 15, 'STORY     GAMES'),
 ('att: OK / cancel',      0xF75F, 10, 'OK     ESC'),
 ('att: crane game',       0xF76B, 10, 'CRANE GAME'),
 ('att: skateboard',       0xF777, 8,  'SKATING'),
 ('att: copycat ghost',    0xF781, 7,  'MIMIC'),
 ('att: wall-push puzzle', 0xF78A, 7,  'PUZZLE'),
 ('att: shinichi juggling',0xF793, 11, 'JUGGLING'),
 ('att: cancel',           0xF7A0, 3,  'ESC'),
 # ---- command window (bank 3, inside code area) ----
 ('cmd A row1',            0xCB27, 17, 'VIEW MAP  ACCUSE'),
 ('cmd A row2 profile',    0xCB3A, 6,  'PEOPLE'),
 ('cmd B row1',            0xCB42, 17, 'VIEW MAP  ACCUSE'),
 ('cmd B row2',            0xCB55, 15, 'PEOPLE    THINK'),
 ('cmd profile alt',       0xFE2D, 6,  'PEOPLE'),
 ('cmd think',             0xD54A, 5,  'THINK'),
 ('accuse title',          0xD249, 7,  'ACCUSE'),
 # ---- accusation name table (bank 3 @0xD262, 8 bytes each: 86 + 6 glyphs + 00) ----
 ('accuse: Tamura',        0xD262, 6,  'Tamura'),
 ('accuse: Owner',         0xD26A, 6,  'Owner'),
 ('accuse: Makoto',        0xD272, 6,  'Makoto'),
 ('accuse: Midori',        0xD27A, 6,  'Midori'),
 ('accuse: Okubo',         0xD282, 6,  'Okubo'),
 ('accuse: Taeko',         0xD28A, 6,  'Taeko'),
 ('accuse: Horiguchi',     0xD292, 6,  'Ken'),
 ('accuse: Mizuho',        0xD29A, 6,  'Mizuho'),
 # ---- results screen (bank 6) ----
 ('result: clear time',    0x183C2, 6,  'TIME'),
 ('result: password',      0x183CA, 5,  ' CODE'),
 ('result: rank label',    0x183D1, 7,  'RANK'),
 ('result: rank D',        0x183E4, 15, 'DDET.BOYS'),
 ('result: rank C',        0x183F4, 8,  'CKOGORO'),
 ('result: rank B',        0x183FD, 10, 'BMEGURE'),
 ('result: rank A',        0x18408, 13, 'ACONANEDOGAWA'),
 ('result: rank S',        0x18416, 14, 'SHOLMES'),
]

# ---- tiles with baked-in dakuten / handakuten marks above the old Japanese labels ----
# (label, file_offset, expected_original_16_bytes_hex, replacement_16_bytes_hex)
PLAIN_BANNER   = '00017e01ffff00000000000000000000'   # title-menu scroll top (tile 0x18)
PLAIN_PAGE     = 'ffff0000000000000000000000000000'   # password book page top (tile 0x12)
PLAIN_FRAME    = 'ffffff00ffff00000000000000000000'   # config box top border (tile 0x16)
TILE_PATCHES = [
 ('menu scroll: dakuten tile',        0x2ECD0, '00017e01ffff00000000050505050000', PLAIN_BANNER),
 ('menu scroll: dakuten tile (copy)', 0x2F2F0, '00017e01ffff00000000050505050000', PLAIN_BANNER),
 ('menu scroll: handakuten tile',     0x2EDE0, '00017e01ffff00000207050502070000', PLAIN_BANNER),
 ('password page: handakuten tile',   0x2EE20, 'ffff0000000000000207050502070000', PLAIN_PAGE),
 ('password page: dakuten tile',      0x2EE30, 'ffff0000000000000000050505050000', PLAIN_PAGE),
 ('code label: handakuten tile',     0x2CF20, 'ffffff000000ff000207050502070000', 'ffffff000000ff000000000000000000'),
 ('code label: dakuten tile',         0x2CF30, 'ffffff000000ff000000050505050000', 'ffffff000000ff000000000000000000'),
 ('mark glyph: dakuten (font 0x0B)',   0x3F5D9, '00000000000000000000050505050000', '00' * 16),
 ('mark glyph: handakuten (font 0x0A)', 0x3F5C9, '00000000000000000207050502070000', '00' * 16),
 ('config box: handakuten tile',      0x3F5E9, 'ffffff00ffff00000207050502070000', PLAIN_FRAME),
 ('config box: dakuten tile',         0x3F5F9, 'ffffff00ffff00000000050505050000', PLAIN_FRAME),
 # ACCUSE screen: the 'やめる' button is a baked 32x16 picture (8 tiles), so it is patched as tiles. 'ESC' = glyph tiles E,S,C of the main font
 # (the same 8x8 letters as the 'ACCUSE' title), 8 px pitch, rows 5-12 of the button, shifted 1 px right of centre and 1 px down (rows 6-12).
 ('accuse button 1/8',            0x34210, '00017e017e0100ffff00800082028202',
   '00017e017e0100ffff00800083038303'),
 ('accuse button 2/8',            0x34220, '00017e017e0100ffff0000004040e2e2',
   '00017e017e0100ffff000000f1f10303'),
 ('accuse button 3/8',            0x34230, '00017e017e0100ffff00000083838181',
   '00017e017e0100ffff000000e1e13333'),
 ('accuse button 4/8',            0x34240, '00017e017e0100ffff00010081800100',
   '00017e017e0100ffff000100e1e03130'),
 ('accuse button 5/8',            0x34250, '810187078101800080008000ff00ff00',
   '830383038303830383038000ff00ff00'),
 ('accuse button 6/8',            0x34260, '535312122525858582820000ff00ff00',
   '0303e1e100000303f1f10000ff00ff00'),
 ('accuse button 7/8',            0x34270, 'e1e192921414111120200000ff00ff00',
   '8383e3e373733333e1e10000ff00ff00'),
 ('accuse button 8/8',            0x34280, 'c1c02120e1e02120c1c00100ff00ff00',
   '0100010001003130e1e00100ff00ff00'),
]

# ---- results rank layouts: 5 ranks (D,C,B,A,S) x 3 rows x 7 cells; byte<0x80 = char index in the rank
# string, 0x80 = blank.  Original had 0x8B (dakuten glyph) cells; English uses none.
RANK_LAYOUT_OFF = 0x18425
_B = 0x80
RANK_LAYOUTS = [
 [_B,_B,_B,0,_B,_B,_B,  1,2,3,4,_B,_B,_B,  5,6,7,8,_B,_B,_B],            # D / DET. / BOYS
 [_B,_B,_B,0,_B,_B,_B,  1,2,3,4,5,6,_B,    _B,_B,_B,_B,_B,_B,_B],        # C / KOGORO
 [_B,_B,_B,0,_B,_B,_B,  1,2,3,4,5,6,_B,    _B,_B,_B,_B,_B,_B,_B],        # B / MEGURE
 [_B,_B,_B,0,_B,_B,_B,  1,2,3,4,5,_B,_B,  6,7,8,9,10,11,12],            # A / CONAN / EDOGAWA
 [_B,_B,_B,0,_B,_B,_B,  1,2,3,4,5,6,_B,    _B,_B,_B,_B,_B,_B,_B],       # S / HOLMES
]
RANK_ORIG_HASH_LEN = 105

# ---- NAME inserts (<08>): 8 far pointers (lo,hi,bank) at 0x1C68B, strings packed from 0x1C6A3 ----
NAME_PTR_TABLE = 0x1C68B
NAME_STR_BASE  = 0x1C6A3
NAME_STR_LIMIT = 0x1C6D5          # first byte that must stay untouched (was 00; 0x1C6D6 starts another table)
NAMES = ['Tamura', 'Owner', 'Makoto', 'Midori', 'Okubo', 'Taeko', 'Ken', 'Mizuho']
NAME_BANK = 7
ORIG_NAME_PTRS = [0x46A3, 0x46A9, 0x46AE, 0x46B4, 0x46BA, 0x46C1, 0x46C7, 0x46CE]


def apply(R, verbose=False):
    """patch bytearray R (original-layout offsets). returns list of problems (empty = ok)."""
    problems = []
    for label, off, n, text in PATCHES:
        if R[off] != 0x80 + n:
            problems.append('%s: header at %05X is %02X, expected %02X' % (label, off, R[off], 0x80 + n)); continue
        if len(text) > n:
            problems.append('%s: "%s" is %d glyphs > %d' % (label, text, len(text), n)); continue
        try:
            codes = encode(text.ljust(n))
        except KeyError as ex:
            problems.append('%s: unsupported character %s' % (label, ex)); continue
        R[off + 1: off + 1 + n] = codes
        if verbose: print('  %-26s %05X %2d  "%s"' % (label, off, n, text))
    for label, off, was, new in TILE_PATCHES:
        if R[off:off + 16].hex() != was:
            problems.append('%s: tile bytes at %05X unexpected %s' % (label, off, R[off:off + 16].hex())); continue
        R[off:off + 16] = bytes.fromhex(new)
        if verbose: print('  tile: %s @%05X' % (label, off))
    # title screen: banner/subtitle tiles + metatile table repoint (generated by import_title.py)
    try:
        from title_tiles_data import TITLE_TILES, TITLE_MAP
    except ImportError:
        TITLE_TILES, TITLE_MAP = [], []
    for tid, off, was, new in TITLE_TILES:
        if R[off:off + 16].hex() != was:
            problems.append('title tile %02X at %05X unexpected %s' % (tid, off, R[off:off + 16].hex())); continue
        R[off:off + 16] = bytes.fromhex(new)
    for cell, off, was, new in TITLE_MAP:
        if R[off] != was:
            problems.append('title map cell %s at %05X is %02X, expected %02X' % (cell, off, R[off], was)); continue
        R[off] = new
    if verbose and TITLE_TILES: print('  title: %d tiles, %d map entries' % (len(TITLE_TILES), len(TITLE_MAP)))
    # rank layouts
    if len(R[RANK_LAYOUT_OFF:RANK_LAYOUT_OFF+105]) == 105 and R[RANK_LAYOUT_OFF] == 0 and R[RANK_LAYOUT_OFF+7] == 4:
        R[RANK_LAYOUT_OFF:RANK_LAYOUT_OFF+105] = bytes(b for l in RANK_LAYOUTS for b in l)
    else:
        problems.append('rank layout table at %05X unexpected' % RANK_LAYOUT_OFF)
    # name table
    for i, p in enumerate(ORIG_NAME_PTRS):
        o = NAME_PTR_TABLE + 3 * i
        if (R[o], R[o + 1], R[o + 2]) != (p & 0xFF, p >> 8, NAME_BANK):
            problems.append('name ptr %d at %05X unexpected %s' % (i, o, R[o:o + 3].hex()))
    if not problems:
        pos = NAME_STR_BASE
        for i, name in enumerate(NAMES):
            data = bytes([0x80 + len(name)]) + encode(name)
            if pos + len(data) > NAME_STR_LIMIT:
                problems.append('name table overflow at %s' % name); break
            R[pos:pos + len(data)] = data
            addr = 0x4000 + (pos - NAME_BANK * 0x4000)
            o = NAME_PTR_TABLE + 3 * i
            R[o], R[o + 1], R[o + 2] = addr & 0xFF, addr >> 8, NAME_BANK
            if verbose: print('  name %d %-8s @%04X' % (i, name, addr))
            pos += len(data)
        # clear any leftover old bytes between pos and the limit (keeps the diff tidy)
        for q in range(pos, NAME_STR_LIMIT): R[q] = 0
    return problems


if __name__ == '__main__':
    import sys
    R = bytearray(open(sys.argv[1] if len(sys.argv) > 1 else 'conan.gb', 'rb').read())
    pr = apply(R, verbose=True)
    print('problems:', pr or 'none')
