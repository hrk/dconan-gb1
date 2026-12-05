import sys
from pyboy import PyBoy
from st2sm import to_sm
st = sys.argv[1]; want = [int(x,16) for x in sys.argv[2].split(',')]
pb = PyBoy('conan.gb', window='null', sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(st, 'rb'))
rom = open('conan.gb', 'rb').read()
pc = pb.register_file.PC; mem = bytes(pb.memory[pc:pc + 12]); bank = 1
for b in range(1, 16):
    if rom[b*0x4000+pc-0x4000:b*0x4000+pc-0x4000+12] == mem: bank = b; break
g = to_sm(pb, rom, bank); g.wlog = []; g.wlo, g.whi = 0xC000, 0xDFFF; g.buttons = 0x10
f0 = g.frame; g.run(f0 + 6); g.buttons = 0; g.run(f0 + 400)
seen = []
for fr, p, bk, a, v in g.wlog:
    if v in want: seen.append((fr - f0, p, bk, a, v))
for s in seen[:60]: print('f%3d pc %04X bank %2d  [%04X]=%02X' % s)
print(len(seen))
pb.stop()
