"""Load a map state, press A, screenshot over frames. usage: map_shot.py state tag"""
import sys
from pyboy import PyBoy
st, tag = sys.argv[1], sys.argv[2]
pb = PyBoy('conan.gb', window='null', sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(st, 'rb'))
pb.screen.image.save('shots/%s_0.png' % tag)
pb.button('a')
for i in range(1, 7):
    for _ in range(40): pb.tick()
    pb.screen.image.save('shots/%s_%d.png' % (tag, i))
m = pb.memory
print(tag, 'LCDC', hex(m[0xFF40]), 'SCX', m[0xFF43], 'SCY', m[0xFF42], 'bank', hex(m[0xFF70]) )
pb.stop()
