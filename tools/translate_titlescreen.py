from PIL import Image

SRC = 'title_original_160x144.png'
K, W, LG, DG = (0, 0, 0), (255, 255, 255), (85, 85, 85), (153, 153, 153)

# Glyphs: 7 rows (0-1 ascender, 2-5 x-height, 6 descender). Missing rows = blank.
def G(*rows):
    rows = list(rows)
    w = max(len(r) for r in rows)
    pad = 7 - len(rows)
    return [r.ljust(w, '.') for r in rows] + ['.' * w] * pad

def low(*rows):  # x-height glyph (rows 2-5, optional descender row 6)
    w = len(rows[0])
    return G('.' * w, '.' * w, *rows)

SANS = {
 'T': G('#####', '..#..', '..#..', '..#..', '..#..', '..#..'),
 'U': G('#..#', '#..#', '#..#', '#..#', '#..#', '.##.'),
 'A': G('.##.', '#..#', '#..#', '####', '#..#', '#..#'),
 'P': G('###.', '#..#', '#..#', '###.', '#...', '#...'),
 'M': G('#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#'),
 'C': G('.###', '#...', '#...', '#...', '#...', '.###'),
 'E': G('####', '#...', '###.', '#...', '#...', '####'),
 'h': G('#...', '#...', '###.', '#..#', '#..#', '#..#'),
 'd': G('...#', '...#', '.###', '#..#', '#..#', '.###'),
 'k': G('#...', '#...', '#..#', '#.#.', '###.', '#..#'),
 'l': G('#', '#', '#', '#', '#', '#'),
 'i': G('#', '.', '#', '#', '#', '#'),
 't': G('...', '.#.', '###', '.#.', '.#.', '..#'),
 'f': G('.##', '#..', '###', '#..', '#..', '#..'),
 'e': low('.##.', '####', '#...', '.###'),
 'n': low('###.', '#..#', '#..#', '#..#'),
 'r': low('#.##', '##..', '#...', '#...'),
 'g': low('.###', '#..#', '.###', '...#', '.##.'),
 'o': low('.##.', '#..#', '#..#', '.##.'),
 'u': low('#..#', '#..#', '#..#', '.###'),
 'm': low('####.', '#.#.#', '#.#.#', '#.#.#'),
 's': low('.###', '##..', '..##', '###.'),
 'a': low('.###', '#..#', '#..#', '.###'),
 'c': low('.###', '#...', '#...', '.###'),
 ' ': G('..', '..'),
}

SERIF = {
 'T': G('#####', '#.#.#', '..#..', '..#..', '..#..', '.###.'),
 'U': G('##.##', '.#..#', '.#..#', '.#..#', '.#..#', '..##.'),
 'A': G('..#..', '..#..', '.#.#.', '.###.', '#...#', '##.##'),
 'P': G('####.', '.#..#', '.#..#', '.###.', '.#...', '###..'),
 'M': G('#...#', '##.##', '#.#.#', '#.#.#', '#...#', '##.##'),
 'C': G('.###', '#..#', '#...', '#...', '#..#', '.##.'),
 'h': G('##..', '.#..', '.##.', '.#.#', '.#.#', '##.#'),
 'd': G('..##', '...#', '.###', '#..#', '#..#', '.###'),
 'k': G('##..', '.#..', '.#.#', '.##.', '.#.#', '##.#'),
 't': G('...', '.#.', '###', '.#.', '.#.', '..#'),
 'e': low('.##.', '####', '#...', '.##.'),
 'n': low('###.', '.#.#', '.#.#', '##.#'),
 'r': low('##.#', '.##.', '.#..', '###.'),
 'g': low('.###', '#..#', '.###', '...#', '###.'),
 'o': low('.##.', '#..#', '#..#', '.##.'),
 'u': low('##.#', '.#.#', '.#.#', '..##'),
 'm': low('#####.', '.#.#.#', '.#.#.#', '##.#.#'),
 's': low('.###', '##..', '..##', '###.'),
 'a': low('.##.', '.###', '#..#', '.###'),
 'c': low('.##.', '#..#', '#...', '.##.'),
 ' ': G('..', '..'),
}

def text_rows(font, s):
    rows = [''] * 7
    for i, ch in enumerate(s):
        g = font[ch]
        for r in range(7):
            rows[r] += g[r] + ('.' if i < len(s) - 1 else '')
    return rows

def blit(im, font, s, cx0, cx1, top, shadow):
    rows = text_rows(font, s)
    w = len(rows[0]) + (1 if shadow else 0)
    x0 = cx0 + (cx1 - cx0 - w) // 2
    px = im.load()
    ink = {(x0 + x, top + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}
    if shadow:
        for (x, y) in ink:
            if (x + 1, y) not in ink:
                px[x + 1, y] = W
    for p in ink:
        px[p] = K
    return w

def build(font, lines):
    im = Image.open(SRC).convert('RGB')
    px = im.load()
    # area 1: x16..143, y56..69 (end-exclusive), fill with colour at its top-left
    bg = px[16, 56]
    for y in range(56, 70):
        for x in range(16, 144):
            px[x, y] = bg
    for (s, top) in lines:
        print(s, blit(im, font, s, 16, 144, top, shadow=False))
    # area 2
    bg = px[16, 72]
    for y in range(72, 80):
        for x in range(16, 144):
            px[x, y] = bg
    print(blit(im, SANS, 'English fan translation', 16, 144, 73, shadow=False))
    assert set(im.getdata()) <= {K, W, LG, DG}
    return im

lines = [('The Underground Amusement', 56), ('Park Murder Case', 63)]
a = build(SERIF, lines); a.save('title_en_serif.png')
b = build(SANS, lines); b.save('title_en_sans.png')
prev = Image.new('RGB', (160 * 2 + 8, 144), (255, 255, 255))
prev.paste(a, (0, 0)); prev.paste(b, (168, 0))
prev.resize((prev.width * 4, prev.height * 4), Image.NEAREST).save('title_en_preview_4x.png')
