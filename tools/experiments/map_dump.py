import sys
from pyboy import PyBoy
st, tag = sys.argv[1], sys.argv[2]
pb = PyBoy('conan.gb', window='null', sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(st, 'rb')); pb.button('a')
for _ in range(240): pb.tick()
m = pb.memory
print('LCDC %02X BGP %02X OBP0 %02X' % (m[0xFF40], m[0xFF47], m[0xFF48]), 'bank regs n/a')
lc = m[0xFF40]; mp = 0x9C00 if lc & 8 else 0x9800
print('BG map base %04X, signed tiles:' % mp, not lc & 0x10)
for r in range(18):
    print('%2d' % r, ' '.join('%02X' % m[mp + r * 32 + c] for c in range(20)))
open('shots/%s_vram.bin' % tag, 'wb').write(bytes(m[0x8000:0x9800]))
open('shots/%s_map.bin' % tag, 'wb').write(bytes(m[0x9800:0xA000]))
print('OAM:'); 
for i in range(40):
    y,x,t,f = [m[0xFE00+4*i+k] for k in range(4)]
    if y: print(i, y-16, x-8, '%02X' % t, '%02X' % f)
pb.stop()
