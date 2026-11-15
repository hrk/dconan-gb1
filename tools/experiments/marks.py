"""Dump the BG tilemap + VRAM of the password and config screens (used to locate baked dakuten tiles).
usage: python3 marks.py rom.gb
"""
import sys
from pyboy import PyBoy
rom=sys.argv[1]
def boot():
    pb=PyBoy(rom,window='null',sound_emulated=False)
    for _ in range(300): pb.tick()
    for _ in range(2):
        pb.button('start',4)
        for _ in range(204): pb.tick()
    return pb
def run(pb,n):
    for _ in range(n): pb.tick()
def dump(pb,label,rows):
    vram=bytes(pb.memory[0x8000:0x9800]); lcdc=pb.memory[0xFF40]; base=0x9C00 if lcdc&8 else 0x9800
    tm=[pb.memory[base+i] for i in range(1024)]
    print('==',label,'LCDC %02X'%lcdc)
    for r in rows:
        print(' row %2d:'%r,' '.join('%02X'%tm[r*32+c] for c in range(20)))
    return vram,tm
pb=boot(); pb.button('down',4); run(pb,30); pb.button('a',4); run(pb,150)
v,tm=dump(pb,'password',[0,1,2,3]); pb.stop()
open('/tmp/pw_vram.bin','wb').write(v)
pb=boot(); pb.button('down',4); run(pb,20); pb.button('down',4); run(pb,20); pb.button('a',4); run(pb,150)
v,tm=dump(pb,'config',[0,1,2,3,6,7,8]); pb.stop()
open('/tmp/cfg_vram.bin','wb').write(v)
