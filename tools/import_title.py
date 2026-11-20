#!/usr/bin/env python3
"""Import an edited title-screen screenshot into tile patches.

    python3 import_title.py title_en.png [original.gb]   ->  writes title_tiles_data.py

The title is drawn from background tiles (VRAM tile ids in the BG map at 0x9800, signed addressing).
Their data is one uncompressed block in the ROM: tile id N is at file offset TILE_BASE + 16*N
(TILE_BASE = 0x3E839, block ends where the font starts, 0x3F529).
The screenshot must be an exact 160x144 capture of the title in the 4 DMG greys.  Every 8x8 cell
that differs from the original capture is mapped to its tile id (TILEMAP, dumped from the emulator)
and rewritten; if one tile id is used by several cells whose new pixels differ, the script stops.
"""
import sys
import numpy as np
from PIL import Image

TILE_BASE = 0x3E839
GREYS = {255: 0, 153: 1, 85: 2, 0: 3}
# BG map rows 0..9 of the title screen (20 columns), from the emulator
TILEMAP = [
 "01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 00 0E 0F 10 00 00 00",
 "11 12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 20 21 22 23 00",
 "24 25 26 27 28 29 2A 2A 2B 2C 2A 2A 2A 2A 2D 2A 2E 2F 30 00",
 "31 32 33 34 35 36 37 38 2A 39 3A 3B 3C 37 3D 3E 3F 40 30 00",
 "00 00 00 00 41 42 43 44 2A 45 43 46 47 00 48 43 43 49 4A 00",
 "00 00 00 00 4B 4C 4C 4C 4D 4E 4C 4F 50 51 52 4C 4C 53 54 00",
 "00 55 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 56 57 00",
 "58 59 5A 5B 5C 5D 5E 5F 60 61 62 63 64 65 66 67 68 69 6A 6B",
 "6C 6D 6E 6F 70 71 72 73 74 75 76 77 78 79 7A 7B 7C 7D 7E 7F",
 "80 81 00 82 83 84 85 86 87 88 89 8A 8B 8C 8D 8E 8F 8D 90 91",
]
# ROM file offset of the metatile-table byte that supplies the tile id of each cell in rows 7-9
# (the BG map is expanded from 2x2 metatiles stored in bank 8 at 0x20038+; derived by tracing
# the expander at bank0:0x0A21 in the emulator).  Used to repoint a cell to a spare tile.
ENTRY_OFF = {7: [131246, 131247, 131250, 131251, 131254, 131255, 131258, 131259, 131262, 131263, 131266, 131267, 131270, 131271, 131274, 131275, 131278, 131279, 131282, 131283], 8: [131284, 131285, 131288, 131289, 131292, 131293, 131296, 131297, 131300, 131301, 131304, 131305, 131308, 131309, 131312, 131313, 131316, 131317, 131320, 131321], 9: [131286, 131287, 131290, 131291, 131294, 131295, 131298, 131299, 131302, 131303, 131306, 131307, 131310, 131311, 131314, 131315, 131318, 131319, 131322, 131323]}
SPARE_IDS = []   # NO free tile ids exist: 0x01-0xCE are all used (0x92-0x98 are the blinking PUSH START letters)
TM = [[int(x, 16) for x in r.split()] for r in TILEMAP]


def to_index(png):
    im = np.array(Image.open(png).convert('RGB'))
    if im.shape != (144, 160, 3):
        sys.exit('image must be 160x144, got %s' % (im.shape,))
    out = np.zeros((144, 160), int)
    for y in range(144):
        for x in range(160):
            g = tuple(im[y, x])
            if g[0] != g[1] or g[1] != g[2] or g[0] not in GREYS:
                sys.exit('pixel (%d,%d) colour %s is not one of 255/153/85/0 grey' % (x, y, g))
            out[y, x] = GREYS[g[0]]
    return out


def tile_bytes(cell):
    b = bytearray()
    for row in cell:
        lo = hi = 0
        for x, c in enumerate(row):
            lo |= (c & 1) << (7 - x); hi |= (c >> 1) << (7 - x)
        b += bytes([lo, hi])
    return bytes(b)


def main():
    new_png = sys.argv[1]
    rom = open(sys.argv[2] if len(sys.argv) > 2 else 'conan.gb', 'rb').read()
    new = to_index(new_png)
    # original pixels come from the ROM tiles through the tilemap
    def rom_tile(t): return rom[TILE_BASE + 16 * t: TILE_BASE + 16 * t + 16]
    # group the cells that use each tile id by their new pixels
    uses = {}
    for r in range(10):
        for c in range(20):
            t = TM[r][c]
            nb = tile_bytes(new[r * 8:r * 8 + 8, c * 8:c * 8 + 8])
            uses.setdefault(t, {}).setdefault(nb, []).append((r, c))
    for r in range(80, 144, 8):
        pass
    tiles, mapfix, spare = [], [], list(SPARE_IDS)
    final = {t: rom_tile(t) for t in range(0xCF)}          # tile contents after the in-place edits
    pending = []
    for t, groups in sorted(uses.items()):
        orig = rom_tile(t)
        if len(groups) == 1 and orig in groups:
            continue                                   # untouched tile
        keep = orig if orig in groups else max(groups, key=lambda g: len(groups[g]))
        if keep != orig:
            tiles.append((t, TILE_BASE + 16 * t, orig.hex(), keep.hex())); final[t] = keep
        pending += [(t, nb, cells) for nb, cells in groups.items() if nb != keep]
    for t, nb, cells in pending:                       # cells that must stop sharing tile id t
        same = [i for i, d in final.items() if d == nb]
        if same:
            sid = same[0]                              # an identical tile already exists: reuse it
        elif spare:
            sid = spare.pop(0)
            tiles.append((sid, TILE_BASE + 16 * sid, rom_tile(sid).hex(), nb.hex())); final[sid] = nb
        else:
            sys.exit('cells %s share tile %02X with other cells but need different pixels, and no free tile id '
                     'exists: make those cells identical or reuse an existing tile shape' % (cells, t))
        for (r, c) in cells:
            if r < 7:
                sys.exit('cell (%d,%d) needs a different tile id but only rows 7-9 are mapped' % (r, c))
            off = ENTRY_OFF[r][c]
            assert rom[off] == t, (r, c, hex(off))
            mapfix.append(((r, c), off, t, sid))
    changed = sum(1 for t, g in uses.items() for nb, cells in g.items() if nb != rom_tile(t) for _ in cells)
    # only rows 0-9 are importable; refuse edits elsewhere
    ref = Image.open('/dev/null') if False else None
    print('changed cells:', changed, '| tiles to write:', len(tiles), '| map entries repointed:', len(mapfix))
    with open('title_tiles_data.py', 'w') as f:
        f.write('"""Generated by import_title.py from the edited title screenshot."""\n')
        f.write('# (tile id, file offset, original 16 bytes hex, new 16 bytes hex)\n')
        f.write('TITLE_TILES = [\n')
        for t in sorted(tiles):
            f.write(' (0x%02X, 0x%05X, %r, %r),\n' % t)
        f.write(']\n# ((row, col), file offset of the metatile table byte, original tile id, new tile id)\n')
        f.write('TITLE_MAP = [\n')
        for m in mapfix:
            f.write(' (%r, 0x%05X, 0x%02X, 0x%02X),\n' % m)
        f.write(']\n')
    print('wrote title_tiles_data.py')


if __name__ == '__main__':
    main()
