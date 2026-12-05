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
  * The pixel art for B2F / B1F comes from the user (HALL / GALLERY below, '#' = black, '.' = white); B3F art is a
    proposal (letters in the same style).  Rows are 7 px tall; only the text zone is cleared, wall pixels are kept.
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
# B3F (proposal): "Store" horizontally (24 px) and "PATH" stacked, one letter per cell (5x7 each).
# Small letters in the style of the HALL / GALLERY art (x-height rows 2-6, ascenders rows 0/1-6).
_LETTERS = {
    'S': [".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###."],
    't': [".#.", "###", ".#.", ".#.", ".#.", ".#.", ".##"],
    'o': ["....", "....", ".##.", "#..#", "#..#", "#..#", ".##."],
    'r': ["...", "...", "#.##", "##..", "#...", "#...", "#..."],
    'e': ["....", "....", ".##.", "#..#", "####", "#...", ".###"],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
}


def _word(text, gap=1):
    cols = []
    for ch in text:
        g = _LETTERS[ch]
        if cols: cols += [[0] * 7] * gap
        cols += [[1 if g[y][x] == '#' else 0 for y in range(7)] for x in range(len(g[0]))]
    return [''.join('#' if col[y] else '.' for col in cols) for y in range(7)]


STORE_WORD = 'Store'
PATH_WORD = 'PATH'


def _rows(art):
    rows = [r for r in art.strip().splitlines()]
    w = {len(r) for r in rows}
    if len(w) != 1 or any(set(r) - set('.#') for r in rows):
        raise ValueError('pixel art must be a rectangle of . and #')
    return rows


# ---------------------------------------------------------------- regions
# (name, [[tile ids per tile row]], clear box (x0, y0, x1, y1) inclusive, art rows, art x, art y)
def _regions():
    out = [
        ('B2F hall',    [[0x26, 0x27, 0x28]], (0, 0, 23, 6), _rows(HALL), 0, 0),
        ('B1F gallery', [[0x44, 0x45, 0x46, 0x47], [0x48, 0x49, 0x4A, 0x4B]], (0, 4, 31, 10), _rows(GALLERY), 0, 4),
        ('B3F storeroom', [[0x58, 0x59, 0x5A]], (0, 0, 23, 6), _word(STORE_WORD), 0, 0),
    ]
    for k, ch in enumerate(PATH_WORD):
        out.append(('B3F passage %s' % ch, [[0x50 + 2 * k, 0x51 + 2 * k]], (1, 0, 14, 6), _LETTERS[ch], 5, 0))
    return out


# original bytes of every tile we touch (guards against a wrong ROM / a double application)
EXPECT = {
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
    for name, grid, (cx0, cy0, cx1, cy1), art, ax, ay in _regions():
        h, w = len(grid) * 8, len(grid[0]) * 8
        if not (0 <= ax and ax + len(art[0]) <= w and 0 <= ay and ay + len(art) <= h):
            problems.append('%s: art %dx%d at (%d,%d) does not fit the %dx%d region' % (name, len(art[0]), len(art), ax, ay, w, h)); continue
        canvas = [[0] * w for _ in range(h)]
        bad = False
        for ty, row in enumerate(grid):
            for tx, tid in enumerate(row):
                o = TILE_BASE + 16 * tid
                if R[o:o + 16].hex() != EXPECT[tid]:
                    problems.append('%s: tile %02X at %05X unexpected %s' % (name, tid, o, R[o:o + 16].hex())); bad = True; continue
                for y, r in enumerate(_decode(R[o:o + 16])):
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
        for ty, row in enumerate(grid):
            for tx, tid in enumerate(row):
                px = [canvas[ty * 8 + y][tx * 8:tx * 8 + 8] for y in range(8)]
                o = TILE_BASE + 16 * tid
                R[o:o + 16] = _encode(px)
        if verbose:
            print('  map label %-16s tiles %s' % (name, ' '.join('%02X' % t for r in grid for t in r)))
    return problems


if __name__ == '__main__':
    import sys
    R = bytearray(open(sys.argv[1] if len(sys.argv) > 1 else 'conan.gb', 'rb').read())
    print('problems:', apply(R, verbose=True) or 'none')
