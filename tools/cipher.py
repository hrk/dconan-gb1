#!/usr/bin/env python3
"""Final-deduction cipher puzzle (S30), adapted to English.

How the puzzle works (bank 2 code 0x52xx, tables at file 0x9xxx; found by tracing the original ROM)
  * Two posters, each a 2-row grid (row 1: 8 cells, row 2: 8 cells).  Cell 8 of row 1 is "ED" (confirm),
    the "!" cell switches poster.  The player moves a cursor and presses A; every A appends the cell to a 14-entry
    position record ($C475) and the cell's character code to a typed-text record ($C48C, "!"/ED are not appended).
  * Position byte = (0x80 if the poster shown AFTER the selection is poster 1) | row<<4 | col (0-based).
  * After 14 selections (or ED) the game compares the records with: positions 0x94AE (14 bytes), typed text 0x94BC (9 bytes).
    14/9 are immediates (0x52E4, 0x52F8, 0x5410, 0x545E); we keep 14 picks = 9 letters + 5 switches.
  * Cell character codes: poster 1 at 0x949E, poster 2 at 0x948E (16 bytes each: row 1 then row 2; FF = ED, FE = "!", 00 = blank).
  * The clue shown in the dialogue is the 14 (row,col) pairs as digits, two text lines, tables 0x9275 / 0x9286 (digit value, 0 = space).
  * The grid itself is a map (bank 9, metatile table 0x253F9, 4 bytes/entry: tl tr bl br); each cell is a metatile whose 3rd
    tile is a glyph tile (ROM 0x29CB0 + 16*(id-0x20)).  Each poster owns 10 glyph slots; a cell may use ANY slot of its own
    poster, so we assign one slot per distinct letter and rewrite the cell index bytes of the map.

The English posters (edit here, then rebuild):  POSTERS and PATH.  Letters: A-Z and space only.
"""
from fonttool import CODES, FONT_BANK15_OFF

# poster 1: row 1 = 7 cells, row 2 = 5 cells (+ "!" fixed in cell 6);  poster 2: row 1 = 4 cells, row 2 = 7 cells (+ "!" in cell 8)
POSTER1 = ("FUN IS ", "FUNKY")      # "Fun is /funky!"
POSTER2 = ("BOOK", "TICKETS")       # "Book / tickets!"
# the solution: (letter, poster it is picked on); '!' picks are inserted automatically.  Spells ITISOKUBO.
PATH = [('I', 1), ('T', 2), ('I', 1), ('S', 1), ('O', 2), ('K', 2), ('U', 1), ('B', 2), ('O', 2)]

# map data (file offsets): cell index bytes per poster/row, 0-based cell order
P1_R1 = [0x249EB, 0x249EC, 0x249ED, 0x249EE, 0x24A6F, 0x24A70, 0x24A71]          # cell 8 (ED) at 0x24A72
P1_R2 = [0x249FB, 0x249FC, 0x249FD, 0x249FE, 0x24A7F]                           # cell 6 "!" at 0x24A80
P2_R1 = [0x249E0, 0x249E1, 0x249E2, 0x249E3]                                    # cells 5-7 blank, 8 ED
P2_R2 = [0x249F0 + i for i in range(7)]                                         # cell 8 "!" at 0x249F7
SLOTS1 = [0x10, 0x27, 0x28, 0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F]           # metatile idx; glyph tile id = metatile[3]
SLOTS2 = [0x0A, 0x03, 0x09, 0x18, 0x19, 0x1A, 0x16, 0x1B, 0x1C, 0x17]
BLANK1, BLANK2 = 0x33, 0x1E
MT_TABLE = 0x253F9
GLYPH_BASE = 0x29CB0
POS_TABLE, TXT_TABLE = 0x94AE, 0x94BC
TAB1, TAB2 = 0x949E, 0x948E                                                     # char codes poster 1 / poster 2
DIG1, DIG2 = 0x9275, 0x9286
EXPECT = {                                                                      # original bytes, to detect a wrong ROM
    TAB1: '38 38 3a 48 58 55 4d ff 3d 3d 49 34 5c fe 00 00', TAB2: '79 3b 5a 4c 00 00 00 ff aa ac bb cd a5 ac bf fe',
    POS_TABLE: '86 15 11 97 92 15 15 97 86 80 81 15 01 00', TXT_TABLE: '4d ac 49 ac 4d 38 38 3b 79',
    DIG1: '01 07 02 06 00 02 02 02 08 00 02 03 02 06 00 02 06', DIG2: '02 08 00 01 07 01 01 00 01 02 02 06 00 01 02 01 01'}
BANG = {1: (1, 5), 2: (1, 7)}                                                   # (row, col) 0-based of "!" on each poster


def _cells(poster):
    """-> list of 16 chars: row 1 (8), row 2 (8); '#' = ED, '!' = switch, ' ' blank."""
    a, b = (POSTER1 if poster == 1 else POSTER2)
    n1, n2 = (7, 5) if poster == 1 else (4, 7)
    assert len(a) <= n1 and len(b) <= n2, 'poster %d text too long' % poster
    r1 = list(a.ljust(n1)) + [' '] * (7 - n1) + ['#']
    r2 = list(b.ljust(n2))
    r2 = r2 + [' '] * (7 - len(r2)) + ['!'] if poster == 2 else r2 + ['!', ' ', ' ']
    return r1 + r2


def solve():
    """-> (positions[14], text[9] letters, digit pairs[14] as strings)"""
    cells = {1: _cells(1), 2: _cells(2)}
    cur, pos, txt, pairs = 1, [], '', []
    for ch, p in PATH:
        while cur != p:
            r, c = BANG[cur]; cur = 3 - cur
            pos.append((0x80 if cur == 1 else 0) | r << 4 | c); pairs.append('%d%d' % (r + 1, c + 1))
        i = cells[p].index(ch)
        r, c = divmod(i, 8)
        pos.append((0x80 if cur == 1 else 0) | r << 4 | c); pairs.append('%d%d' % (r + 1, c + 1)); txt += ch
    return pos, txt, pairs


def _digits(pairs):
    # same grouping as the original clue: line 1 = 4+4+4+2 pairs digits "xxxx xxxx xxxx xx", line 2 = "xx xxxx xxxx xxxx"
    s1 = ' '.join([''.join(pairs[0:2]), ''.join(pairs[2:4]), ''.join(pairs[4:6]), pairs[6]])
    s2 = ' '.join([pairs[7], ''.join(pairs[8:10]), ''.join(pairs[10:12]), ''.join(pairs[12:14])])
    f = lambda s: bytes(0 if ch == ' ' else int(ch) for ch in s)
    return f(s1), f(s2), s1, s2


def _glyph(R, ch):
    o = FONT_BANK15_OFF + CODES[ch] * 16
    return bytes(R[o:o + 16])


def apply(R, verbose=False):
    errs = []
    for a, h in EXPECT.items():
        if bytes(R[a:a + len(h.split())]) != bytes.fromhex(h):
            errs.append('cipher: unexpected original bytes at 0x%05X' % a)
    if errs: return errs
    pos, txt, pairs = solve()
    assert len(pos) == 14 and len(txt) == 9, (len(pos), len(txt))
    # 1. glyph slots + cell index bytes
    for poster, slots, blank, r1, r2 in ((1, SLOTS1, BLANK1, P1_R1, P1_R2), (2, SLOTS2, BLANK2, P2_R1, P2_R2)):
        cells = _cells(poster)
        letters = sorted({c for c in cells if c.isalpha()})
        if len(letters) > len(slots):
            errs.append('cipher: poster %d needs %d distinct letters, only %d glyph slots' % (poster, len(letters), len(slots))); continue
        slot_of = dict(zip(letters, slots))
        for row, addrs in ((0, r1), (1, r2)):
            for i, a in enumerate(addrs):
                ch = cells[row * 8 + i]
                R[a] = blank if ch == ' ' else slot_of[ch]
        for ch, idx in slot_of.items():
            tid = R[MT_TABLE + 4 * idx + (2 if poster == 1 else 3)]   # poster 1 cell = [18 19 g 15], poster 2 cell = [19 18 15 g]
            assert 0x20 <= tid <= 0x3E, hex(tid)
            R[GLYPH_BASE + 16 * (tid - 0x20):GLYPH_BASE + 16 * (tid - 0x20) + 16] = _glyph(R, ch)
    # the kana ぼ/ダ/ド cells carry dakuten tiles (0x1D) in the top-right of their metatile: make them plain
    for idx in SLOTS2: R[MT_TABLE + 4 * idx + 1] = 0x18
    # 2. cell character codes
    for poster, addr in ((1, TAB1), (2, TAB2)):
        for i, c in enumerate(_cells(poster)):
            R[addr + i] = 0xFF if c == '#' else 0xFE if c == '!' else CODES[c]
    # 3. expected records and clue digits
    R[POS_TABLE:POS_TABLE + 14] = bytes(pos)
    R[TXT_TABLE:TXT_TABLE + 9] = bytes(CODES[c] for c in txt)
    d1, d2, s1, s2 = _digits(pairs)
    assert len(d1) == 17 and len(d2) == 17
    R[DIG1:DIG1 + 17] = d1; R[DIG2:DIG2 + 17] = d2
    if verbose:
        print('cipher: text %s, clue "%s" / "%s"' % (txt, s1, s2))
        print('cipher: positions', ' '.join('%02X' % p for p in pos))
    return errs


if __name__ == '__main__':
    p, t, pairs = solve()
    print(t, pairs); print(_digits(pairs)[2:])
    for n in (1, 2):
        c = _cells(n); print(n, ''.join(c[:8]), '|', ''.join(c[8:]))
