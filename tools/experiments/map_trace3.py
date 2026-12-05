import sys
from pyboy import PyBoy
from st2sm import to_sm
st = sys.argv[1]
pb = PyBoy('conan.gb', window='null', sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(st, 'rb'))
rom = open('conan.gb', 'rb').read()
pc = pb.register_file.PC; mem = bytes(pb.memory[pc:pc + 12]); bank = 1
for b in range(1, 16):
    if rom[b*0x4000+pc-0x4000:b*0x4000+pc-0x4000+12] == mem: bank = b; break
g = to_sm(pb, rom, bank); g.buttons = 0x10
seen = {}
def h(s):
    w = s.wram
    key = (w[0x268], w[0x269], w[0x26A], w[0x26B], w[0x26C], w[0x26D], w[0x26E], s.R[1], s.R[0], s.R[2], s.R[3])
    seen.setdefault(key, s.frame)
g.hooks = {0x09FF: h}
f0 = g.frame; g.run(f0 + 6); g.buttons = 0; g.run(f0 + 120)
for k, f in seen.items():
    print('f%d mapptr %02X%02X bank %d | tbl %02X%02X bank %d off %02X | BC=%02X%02X DE=%02X%02X' % (f - f0, k[1], k[0], k[2], k[4], k[3], k[5], k[6], k[8], k[7], k[9], k[10]))
pb.stop()
