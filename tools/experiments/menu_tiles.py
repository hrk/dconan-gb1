"""Dump the title-menu BG tilemap and VRAM (first step of the dakuten hunt).
"""
import sys
from pyboy import PyBoy
pb=PyBoy('conan.gb',window='null',sound_emulated=False)
for _ in range(300): pb.tick()
pb.button('start',4)
for _ in range(204): pb.tick()
vram=bytes(pb.memory[0x8000:0x9800])
lcdc=pb.memory[0xFF40]; print('LCDC %02X'%lcdc, 'SCX',pb.memory[0xFF43],'SCY',pb.memory[0xFF42])
bgmap=0x9C00 if lcdc&8 else 0x9800
tm=[pb.memory[bgmap+i] for i in range(1024)]
for r in range(18): print(' '.join('%02X'%tm[r*32+c] for c in range(20)))
open('/tmp/menu_vram.bin','wb').write(vram)
import pickle; pickle.dump((tm,lcdc),open('/tmp/menu_tm.pkl','wb'))
pb.stop()
