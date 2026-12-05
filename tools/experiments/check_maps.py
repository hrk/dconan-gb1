"""Render the three floor maps from the patched ROM, using a user state (original ROM) to reach the map screen.
usage: check_maps.py rom.gb out_prefix   (needs the two a_for_map_*.state files)
B3F is not reachable from the states: its expanded map (bank 8 0x20A7E, metatiles 0x204E8) is written into the BG map."""
import sys
from pyboy import PyBoy
from PIL import Image
rom_path, pre = sys.argv[1], sys.argv[2]
U = '/mnt/user-data/uploads/'
S = {'b2f': U + '4cd0884e-a_for_map_HALL.left.state', 'b1f': U + '378eab90-a_for_map_GALLERY.left.state'}
rom = open(rom_path, 'rb').read()
def expand(o, T=0x204E8):
    rows = []
    for r in range(9):
        a, b = [], []
        for c in range(10):
            t = rom[T + 4 * rom[o + 10 * r + c]:][:4]
            a += [t[0], t[1]]; b += [t[2], t[3]]
        rows += [a, b]
    return rows
ims = []
for k, st in S.items():
    pb = PyBoy(rom_path, window='null', sound_emulated=False); pb.set_emulation_speed(0)
    pb.load_state(open(st, 'rb')); pb.button('a')
    for _ in range(240): pb.tick()
    im = pb.screen.image.copy(); ims.append(im); im.save('%s_%s.png' % (pre, k))
    if k == 'b2f':                                  # reuse the loaded tiles for B3F
        m = pb.memory
        for y, row in enumerate(expand(0x20A7E)):
            for x, t in enumerate(row): m[0x9800 + 32 * y + x] = t
        for _ in range(3): pb.tick()
        im3 = pb.screen.image.copy(); im3.save('%s_b3f.png' % pre)
    pb.stop()
W = Image.new('RGB', (160 * 3 * 2, 144 * 2), 'white')
for i, im in enumerate([ims[0], ims[1], im3]): W.paste(im.convert('RGB').resize((320, 288), Image.NEAREST), (i * 320, 0))
W.save('%s_all.png' % pre)
