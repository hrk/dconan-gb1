"""Experiment: third variant of hooktest.py.
"""
import sys
from pyboy import PyBoy
pb=PyBoy(sys.argv[1],window='null',sound_emulated=False)
pb.set_emulation_speed(0)
ev={k:[] for k in ('3752','191C','193C','195B','1942')}
for k in ev:
    a=int(k,16)
    pb.hook_register(0,a,(lambda kk:(lambda c:ev[kk].append((pb.frame_count,pb.memory[0xC2BA],pb.memory[0xC2B9]))))(k),None)
btn=['a','a','a','start','a','a','b','a']
for f in range(int(sys.argv[2])):
    if f%12==0: pb.button(btn[(f//12)%len(btn)],3)
    pb.tick()
for k,v in ev.items(): print(k,len(v),v[:14])
pb.stop()
