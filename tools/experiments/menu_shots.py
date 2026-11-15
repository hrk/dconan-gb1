"""Screenshot the first screens after boot (title/menu) of a ROM.
usage: python3 menu_shots.py rom.gb out_prefix
"""
import sys
from pyboy import PyBoy
rom=sys.argv[1]; pre=sys.argv[2]
pb=PyBoy(rom,window='null',sound_emulated=False)
def run(n):
    for _ in range(n): pb.tick()
def press(b,hold=4,after=40):
    pb.button(b,hold); run(hold+after)
run(300); pb.screen.image.save(pre+'_0.png')
for k,(b,w) in enumerate([('start',200),('start',200),('a',200),('a',200)],1):
    press(b,4,w); pb.screen.image.save(pre+'_%d.png'%k)
pb.stop()
