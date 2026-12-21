#!/usr/bin/env python3
"""Map screens (B1F / B2F / B3F): the Japanese room labels baked into background tiles.

How the map screen works (found with the save states a_for_map_HALL / a_for_map_GALLERY)
  * Three floor maps use one shared 77-tile block, VRAM ids 0x10-0x5C, uncompressed in ROM: tile id N is at
    file offset TILE_BASE + 16*N (TILE_BASE = 0x32CF0; bank 12, loaded to 0x9100 by tile-load record 12 at 0x1C048).
  * The maps themselves are 10x9 bytes of 2x2 "metatile" indices (bank 8, descriptors at 0x1C210 / 0x1C218 / 0x1C220:
    B2F 0x209CA, B1F 0x20A24, B3F 0x20A7E; metatile table 0x204E8, 4 tile ids per metatile), expanded by the routine at
    bank0:0x0A21.  The labels are ordinary tiles of the map, so editing the tile pixels in place is enough.
  * Label tiles (all used by exactly one floor, checked against the expanded maps):
        B2F "ho-ru"     ids 0x26-0x28   3 tiles x 1 row           text rows 0-6 of the 8 px rows
        B1F "kairou"    ids 0x44-0x47 / 0x48-0x4B  4 x 2 tiles    text rows 4-10 of the 16 px block, wall line at row 15
        B3F "nukemichi" ids 0x50-0x57   vertical text, 4 cells of 2 tiles (16x8, walls at x=0 and x=15)
        B3F "souko"     ids 0x58-0x5A   3 tiles x 1 row
  * The English B3F labels are bigger than the Japanese ones (PASSAGE: 8 cells instead of 4, Storeroom: 2 text rows), so B3F gets
    extra tiles and metatiles: the tile block is copied to bank 20 with 5 extra tiles (ids 0x5D-0x61; tile-load record 12 now
    loads 82 tiles), and B3F gets its own copy of the metatile table in bank 20 (+4 metatiles 0x4E-0x51; its descriptor at
    0x1C220 is repointed and 4 map bytes at 0x20A7E change).  B1F/B2F keep the original table.
  * The pixel art for B2F / B1F comes from the user (HALL / GALLERY below, '#' = black, '.' = white); B3F art
    (PASSAGE / STOREROOM) comes from the user as well.  Rows are 7 px tall; only the text zone is cleared, wall pixels are kept.
"""

TILE_BASE = 0x32CF0

# ---------------------------------------------------------------- pixel art ('#' black, '.' white)
HALL = """
....#...#......#.#.....
....#...#......#.#.....
....#...#.###..#.#.....
....#####....#.#.#.....
....#...#..###.#.#.....
....#...#.#..#.#.#.....
....#...#..###.#.#.....
"""
GALLERY = """
.###.......#.#................
#...#......#.#................
#.....###..#.#..##..#.##.#..#.
#........#.#.#.#..#.##...#..#.
#..##..###.#.#.####.#.....###.
#...#.#..#.#.#.#....#.......#.
.###...###.#.#..###.#....###..
"""
# B3F: PASSAGE is 5 px wide, 9 cells of 8 rows. The gap in the middle (2 cells, lines 33-50) is where the game draws the 16 px marker sprite;
# STOREROOM is two text rows ("Store" / "room").
PASSAGE = """
####.
#...#
#...#
####.
#....
#....
#....
.....
.....
.....
###..
...#.
.###.
#..#.
.###.
.....
.....
.....
.###.
#....
.##..
...#.
###..
.....
.....
.....
.###.
#....
.##..
...#.
###..
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
.....
###..
...#.
.###.
#..#.
.###.
.....
.....
.....
.###.
#..#.
.###.
...#.
###..
.....
.....
.....
.##..
#..#.
####.
#....
.###.
"""
STOREROOM = """
.###....................
#...#..#................
#.....###..##..#.##..##.
.###...#..#..#.##...#..#
....#..#..#..#.#....####
#...#..#..#..#.#....#...
.###...##..##..#.....###
........................
........................
........................
..#.##..##...##..####...
..##...#..#.#..#.#.#.#..
..#....#..#.#..#.#.#.#..
..#....#..#.#..#.#.#.#..
..#.....##...##..#.#.#..
"""


def _rows(art):
    rows = [r for r in art.strip().splitlines()]
    w = {len(r) for r in rows}
    if len(w) != 1 or any(set(r) - set('.#') for r in rows):
        raise ValueError('pixel art must be a rectangle of . and #')
    return rows


# ---------------------------------------------------------------- regions
# (name, [[tile ids per tile row]], clear box (x0, y0, x1, y1) inclusive, art rows, art x, art y)
def _regions():
    return [
        ('B2F hall',    [[0x26, 0x27, 0x28]], (0, 0, 23, 6), _rows(HALL), 0, 0),
        ('B1F gallery', [[0x44, 0x45, 0x46, 0x47], [0x48, 0x49, 0x4A, 0x4B]], (0, 4, 31, 10), _rows(GALLERY), 0, 4),
        # vertical label, 9 cells; letters repeat (a, s) and share their tiles; row 4 is the plain corridor (marker sprite goes here)
        ('B3F passage', [[0x50, 0x51], [0x52, 0x53], [0x54, 0x55], [0x54, 0x55], [0x1E, 0x1F], [0x1E, 0x1F], [0x52, 0x53], [0x56, 0x57], [0x5D, 0x5E]],
         (1, 0, 14, 71), _rows(PASSAGE), 6, 0),
        ('B3F storeroom', [[0x58, 0x59, 0x5A], [0x5F, 0x60, 0x61]], (0, 0, 23, 15), _rows(STOREROOM), 0, 0),
    ]


# original bytes of every tile we touch (guards against a wrong ROM / a double application)
EXPECT = {
 0x1E: '80808080808080808080808080808080', 0x1F: '01010101010101010101010101010101',
 0x26: '1010fefe101054545252929292920000', 0x27: '0000000000007c7c0000000000000000',
 0x28: '10101010505050505252545498980000',
 0x44: '000000000000000020202424f2f24a4a', 0x45: '00000000000000000000848482828282',
 0x46: '00000000000000007070101020207878', 0x47: '0000000000000000303000003838c4c4',
 0x48: '4848888830300000000000000000ffff', 0x49: '8282606000000000000000000000ffff',
 0x4A: '8484040418180000000000000000ffff', 0x4B: '0404080830300000000000000000ffff',
 0x50: '81818585878785858a8a8a8a84848080', 0x51: '01010101c1c121216161a1a1c1c10101',
 0x52: '80808989888888888888848480808080', 0x53: '4141e1e1414141414141414181810101',
 0x54: '87878181818187878a8a8a8a8c8c8080', 0x55: '0101010101014141c1c1616181810101',
 0x56: '81818787828287878888808083838080', 0x57: '01018181010181814141414181810101',
 0x58: '484848481010fcfc2020404038380000', 0x59: '303000003838c4c40404080830300000',
 0x5A: '00003c3c02020404000040403e3e0000',
}
NEW_TILES = {0x5D: 0x1E, 0x5E: 0x1F, 0x5F: None, 0x60: None, 0x61: None}     # new tile id -> tile it starts as (None = blank)
NEW_EXPECT = {0x5D: EXPECT[0x1E], 0x5E: EXPECT[0x1F], 0x5F: '00' * 16, 0x60: '00' * 16, 0x61: '00' * 16}

# relocation (bank 20 = file 0x50000, bus address 0x4000)
BLOCK_ID0, BLOCK_N = 0x10, 77
NEW_BLOCK = 0x50000                  # 82 tiles = 0x520 bytes
NEW_TABLE = 0x50600                  # metatile table copy: 78 entries + 4 new
OLD_TABLE = 0x204E8
REC12 = 0x1C000 + 6 * 12             # tile-load record: count, bank, src lo, src hi, dest lo, dest hi
DESC_B3F = 0x1C1F0 + 8 * 6           # map descriptor: 01, map ptr (2), bank, table ptr (2), table bank, 01
MAP_B3F = 0x20A7E
MAP_EDITS = [(52, 0x43, 0x4E), (62, 0x43, 0x4F), (56, 0x46, 0x50), (57, 0x00, 0x51)]   # (index in the 10x9 map, old idx, new idx)
NEW_META = {0x4E: (0x52, 0x53, 0x56, 0x57), 0x4F: (0x5D, 0x5E, 0x1E, 0x1F), 0x50: (0x1E, 0x5F, 0x1E, 0x00), 0x51: (0x60, 0x61, 0x00, 0x00)}


def _decode(b):
    return [[((b[2 * y] >> (7 - x)) & 1) | (((b[2 * y + 1] >> (7 - x)) & 1) << 1) for x in range(8)] for y in range(8)]


def _encode(px):
    out = bytearray()
    for row in px:
        lo = hi = 0
        for x, c in enumerate(row):
            lo |= (c & 1) << (7 - x); hi |= (c >> 1) << (7 - x)
        out += bytes([lo, hi])
    return bytes(out)


def apply(R, verbose=False):
    """patch bytearray R (original-layout offsets). returns list of problems (empty = ok)."""
    problems = []
    if len(R) < NEW_BLOCK + 0x800: R.extend(bytes(NEW_BLOCK + 0x800 - len(R)))
    if bytes(R[REC12:REC12 + 6]) != bytes([BLOCK_N, 0x0C, 0xF0, 0x6D, 0x00, 0x91]) or bytes(R[DESC_B3F:DESC_B3F + 8]) != bytes.fromhex('01 7e 4a 08 e8 44 08 01'.replace(' ', '')):
        return ['maps: tile record 12 / B3F descriptor are not the expected original bytes']
    for idx, old, new in MAP_EDITS:
        if R[MAP_B3F + idx] != old: return ['maps: B3F map byte %d is %02X, expected %02X' % (idx, R[MAP_B3F + idx], old)]
    extra = {}                                              # tile id -> 16 bytes, for the new tiles 0x5D-0x61
    for tid, src in NEW_TILES.items():
        extra[tid] = bytes(R[TILE_BASE + 16 * src:TILE_BASE + 16 * src + 16]) if src else bytes(16)
    def get(tid): return extra[tid] if tid in extra else bytes(R[TILE_BASE + 16 * tid:TILE_BASE + 16 * tid + 16])
    def put(tid, b):
        if tid in extra: extra[tid] = b
        else: R[TILE_BASE + 16 * tid:TILE_BASE + 16 * tid + 16] = b
    for name, grid, (cx0, cy0, cx1, cy1), art, ax, ay in _regions():
        h, w = len(grid) * 8, len(grid[0]) * 8
        if not (0 <= ax and ax + len(art[0]) <= w and 0 <= ay and ay + len(art) <= h):
            problems.append('%s: art %dx%d at (%d,%d) does not fit the %dx%d region' % (name, len(art[0]), len(art), ax, ay, w, h)); continue
        canvas = [[0] * w for _ in range(h)]
        bad = False
        for ty, row in enumerate(grid):
            for tx, tid in enumerate(row):
                b = get(tid)
                if b.hex() != (NEW_EXPECT if tid in NEW_EXPECT else EXPECT)[tid]:
                    problems.append('%s: tile %02X unexpected %s' % (name, tid, b.hex())); bad = True; continue
                for y, r in enumerate(_decode(b)):
                    canvas[ty * 8 + y][tx * 8:tx * 8 + 8] = r
        if bad:
            continue
        for y in range(cy0, cy1 + 1):                      # clear the old text (it must be plain black on white)
            for x in range(cx0, cx1 + 1):
                if canvas[y][x] not in (0, 3):
                    problems.append('%s: pixel (%d,%d) is %d, expected 0 or 3' % (name, x, y, canvas[y][x])); bad = True
                canvas[y][x] = 0
        if bad:
            continue
        for y, r in enumerate(art):
            for x, ch in enumerate(r):
                if ch == '#':
                    canvas[ay + y][ax + x] = 3
        done = {}
        for ty, row in enumerate(grid):
            for tx, tid in enumerate(row):
                px = [canvas[ty * 8 + y][tx * 8:tx * 8 + 8] for y in range(8)]
                enc = _encode(px)
                if done.setdefault(tid, enc) != enc:
                    problems.append('%s: tile %02X is used twice with different pixels (repeated letters must be identical)' % (name, tid))
                put(tid, enc)
        if verbose:
            print('  map label %-16s tiles %s' % (name, ' '.join('%02X' % t for r in grid for t in r)))
    if problems:
        return problems
    # relocate the tile block (+5 tiles) and give B3F its own metatile table
    a = TILE_BASE + 16 * BLOCK_ID0
    R[NEW_BLOCK:NEW_BLOCK + 16 * BLOCK_N] = R[a:a + 16 * BLOCK_N]
    for tid in sorted(extra):
        o = NEW_BLOCK + 16 * (tid - BLOCK_ID0); R[o:o + 16] = extra[tid]
    R[REC12:REC12 + 6] = bytes([BLOCK_N + len(extra), 0x14, 0x00, 0x40, 0x00, 0x91])
    tab = bytearray(R[OLD_TABLE:OLD_TABLE + 4 * 0x4E])
    tab[4 * 0x48:4 * 0x48 + 4] = bytes([0x54, 0x55, 0x54, 0x55])                 # 's' 's'
    for idx, t in sorted(NEW_META.items()): tab += bytes(t)
    R[NEW_TABLE:NEW_TABLE + len(tab)] = tab
    R[DESC_B3F + 4:DESC_B3F + 7] = bytes([NEW_TABLE & 0xFF, 0x40 | (NEW_TABLE >> 8 & 0x3F), 0x14])
    for idx, old, new in MAP_EDITS: R[MAP_B3F + idx] = new
    if verbose:
        print('  B3F: tile block + %d tiles -> bank 20, metatile table -> 0x%05X (+%d metatiles)' % (len(extra), NEW_TABLE, len(NEW_META)))
    return problems


if __name__ == '__main__':
    import sys
    R = bytearray(open(sys.argv[1] if len(sys.argv) > 1 else 'conan.gb', 'rb').read())
    print('problems:', apply(R, verbose=True) or 'none')
