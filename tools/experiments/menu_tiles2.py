"""Dump tilemap/VRAM one screen later and report which VRAM tiles do not exist verbatim in the ROM.
"""
import sys,pickle
from pyboy import PyBoy
pb=PyBoy('conan.gb',window='null',sound_emulated=False)
for _ in range(300): pb.tick()
for _ in range(2):
    pb.button('start',4)
    for _ in range(204): pb.tick()
vram=bytes(pb.memory[0x8000:0x9800]); lcdc=pb.memory[0xFF40]
bgmap=0x9C00 if lcdc&8 else 0x9800
tm=[pb.memory[bgmap+i] for i in range(1024)]
print('LCDC %02X unsigned-tiles=%d'%(lcdc,bool(lcdc&0x10)))
for r in range(18): print(' '.join('%02X'%tm[r*32+c] for c in range(20)))
open('/tmp/menu2_vram.bin','wb').write(vram); pickle.dump(tm,open('/tmp/menu2_tm.pkl','wb'))
R=open('conan.gb','rb').read()
miss=set()
for r in range(18):
    for c in range(20):
        t=tm[r*32+c]
        if t==0: continue
        ch=vram[t*16:t*16+16] if lcdc&0x10 else None
        if ch is None: continue
        p=R.find(ch)
        if p<0: miss.add(t)
        elif r in(2,3,4,5,8,9,10): pass
print('tiles not found raw:',sorted(miss))
pb.stop()
