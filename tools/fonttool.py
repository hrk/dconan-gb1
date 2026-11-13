#!/usr/bin/env python3
"""English glyphs for the Conan GB font. Glyphs are 8x8, drawn here as 6-wide ASCII art
(columns 1..6 of the tile, like the original capitals). '#'=black, '.'=white.
They overwrite the (now unused) hiragana glyph slots 0x34.. in bank 15 at 0x7529 (idx == code)."""

FONT_BANK15_OFF = 15 * 0x4000 + (0x7529 - 0x4000)

def G(*rows):
    rows = list(rows)
    while len(rows) < 8: rows.append("......")
    assert len(rows) == 8 and all(len(r) == 6 for r in rows), rows
    return rows

E = "......"
GLYPHS = {
 'a': G(E,E,".####.","....##",".#####","##..##",".#####"),
 'b': G("##....","##....","#####.","##..##","##..##","##..##","#####."),
 'c': G(E,E,".####.","##..##","##....","##..##",".####."),
 'd': G("....##","....##",".#####","##..##","##..##","##..##",".#####"),
 'e': G(E,E,".####.","##..##","######","##....",".####."),
 'f': G("..###.",".##...","#####.",".##...",".##...",".##...",".##..."),
 'g': G(E,E,".#####","##..##","##..##",".#####","....##",".####."),
 'h': G("##....","##....","#####.","##..##","##..##","##..##","##..##"),
 'i': G("..##..",E,".###..","..##..","..##..","..##..",".####."),
 'j': G("...##.",E,"..###.","...##.","...##.","...##.","...##.",".###.."),
 'k': G("##....","##....","##..##","##.##.","####..","##.##.","##..##"),
 'l': G(".###..","..##..","..##..","..##..","..##..","..##..",".####."),
 'm': G(E,E,"##.##.","######","#.##.#","#.##.#","#.##.#"),
 'n': G(E,E,"#####.","##..##","##..##","##..##","##..##"),
 'o': G(E,E,".####.","##..##","##..##","##..##",".####."),
 'p': G(E,E,"#####.","##..##","##..##","#####.","##....","##...."),
 'q': G(E,E,".#####","##..##","##..##",".#####","....##","....##"),
 'r': G(E,E,"#.###.","##..##","##....","##....","##...."),
 's': G(E,E,".#####","##....",".####.","....##","#####."),
 't': G(E,".##...","#####.",".##...",".##...",".##.##","..###."),
 'u': G(E,E,"##..##","##..##","##..##","##..##",".#####"),
 'v': G(E,E,"##..##","##..##","##..##",".####.","..##.."),
 'w': G(E,E,"#.##.#","#.##.#","#.##.#","######",".#..#."),
 'x': G(E,E,"##..##",".####.","..##..",".####.","##..##"),
 'y': G(E,E,"##..##","##..##","##..##",".#####","....##",".####."),
 'z': G(E,E,"######","...##.","..##..",".##...","######"),
 ',': G(E,E,E,E,"..##..","..##..",".##...",".#...."),
 '.': G(E,E,E,E,E,"..##..","..##.."),
 "'": G("..##..","..##..",".##...",E),
 '"': G(".##.##",".##.##",".#..#.",E),
 ':': G(E,E,"..##..","..##..",E,"..##..","..##.."),
 ';': G(E,E,"..##..","..##..",E,"..##..","..##..",".##..."),
 '-': G(E,E,E,E,".####.",E),
 '(': G("..##..",".##...","##....","##....","##....",".##...","..##.."),
 ')': G("..##..","...##.","....##","....##","....##","...##.","..##.."),
 '/': G("....##","....##","...##.","..##..",".##...","##....","##...."),
 '&': G(".###..","##.##.",".###..","###.##","##.###","##..##",".###.#"),
 '<': G(E, E, "...##.", ".##...", "##....", ".##...", "...##."),
 '>': G(E, E, ".##...", "...##.", "....##", "...##.", ".##..."),
 '…': G(E, E, E, E, E, "#.#.#.", "#.#.#."),
}
# code assignment: a-z -> 0x34..0x4D ; punctuation after
CODES = {}
for i, ch in enumerate("abcdefghijklmnopqrstuvwxyz"): CODES[ch] = 0x34 + i
for i, ch in enumerate(",.'\":;-()/&<>…"): CODES[ch] = 0x4E + i
# pre-existing glyphs we keep using
#CODES.update({' ': 0x00, '!': 0xCA, '?': 0xCB, '…': 0xCE, '+': 0xCF})
CODES.update({' ': 0x00, '!': 0xCA, '?': 0xCB, '+': 0xCF})
for i in range(10): CODES[str(i)] = 0x10 + i
for i in range(26): CODES[chr(65 + i)] = 0x1A + i

def tile_bytes(rows):
    out = bytearray()
    for r in rows:
        bits = 0
        for x, c in enumerate("." + r + "."):
            if c == '#': bits |= 0x80 >> x
        out += bytes([bits, bits])          # both planes => colour 3 (black)
    return bytes(out)

def apply_font(R):
    for ch, rows in GLYPHS.items():
        idx = CODES[ch]                      # glyph idx == code for 0x34..0x65
        R[FONT_BANK15_OFF + idx * 16: FONT_BANK15_OFF + idx * 16 + 16] = tile_bytes(rows)
    return R

def encode(s):
    """English text -> glyph code bytes (raises KeyError on unsupported characters)."""
    out = bytearray()
    for ch in s:
        out.append(CODES[ch])
    return bytes(out)

def preview(path, scale=6):
    from PIL import Image
    allc = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789!?,.'\":;-()/&+…<>"]
    # render using a scratch copy of the font that has glyphs applied
    return allc

if __name__ == "__main__":
    pass

def render_text(R, lines, scale=5, pad=4):
    from PIL import Image
    pal=[255,170,85,0]
    W=max(len(l) for l in lines)*8+pad*2; H=len(lines)*10+pad*2
    img=Image.new('L',(W,H),255); px=img.load()
    for ly,l in enumerate(lines):
        for lx,ch in enumerate(l):
            code=CODES[ch]; idx=R[0x26AF+code]; o=FONT_BANK15_OFF+idx*16
            for y in range(8):
                lo,hi=R[o+y*2],R[o+y*2+1]
                for x in range(8):
                    px[pad+lx*8+x,pad+ly*10+y]=pal[((hi>>(7-x))&1)<<1|((lo>>(7-x))&1)]
    return img.resize((W*scale,H*scale),Image.NEAREST)
