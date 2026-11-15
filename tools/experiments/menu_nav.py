"""Screenshot the title menu, password and config screens of a ROM.
usage: python3 menu_nav.py rom.gb out_prefix
"""
import sys
from pyboy import PyBoy
rom,pre=sys.argv[1],sys.argv[2]
def boot():
    pb=PyBoy(rom,window='null',sound_emulated=False)
    for _ in range(300): pb.tick()
    for _ in range(2):
        pb.button('start',4)
        for _ in range(204): pb.tick()
    return pb
def run(pb,n):
    for _ in range(n): pb.tick()
# password screen: down once, A
pb=boot(); pb.screen.image.save(pre+'_menu.png')
pb.button('down',4); run(pb,30); pb.screen.image.save(pre+'_menu_dn1.png')
pb.button('a',4); run(pb,120); pb.screen.image.save(pre+'_pass.png')
run(pb,60); pb.screen.image.save(pre+'_pass2.png'); pb.stop()
# config
pb=boot(); pb.button('down',4); run(pb,20); pb.button('down',4); run(pb,20)
pb.button('a',4); run(pb,120); pb.screen.image.save(pre+'_cfg.png'); pb.stop()
