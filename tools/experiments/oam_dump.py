"""Print the sprite table (OAM) of the menu/password/config screens (to rule out sprites as the source of marks).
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
def oam(pb,label):
    print('==',label)
    for i in range(40):
        y,x,t,f=[pb.memory[0xFE00+i*4+k] for k in range(4)]
        if y not in (0,) and y<160: print('  spr%02d y=%3d x=%3d tile=%02X flags=%02X'%(i,y,x,t,f))
pb=boot(); oam(pb,'title menu')
pb.button('down',4); run(pb,30); oam(pb,'menu cursor on PASSWORD')
pb.button('a',4); run(pb,150); oam(pb,'password screen'); pb.stop()
pb=boot(); pb.button('down',4); run(pb,20); pb.button('down',4); run(pb,20)
pb.button('a',4); run(pb,150); oam(pb,'config'); pb.stop()
