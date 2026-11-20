"""Experiment: hook the scene-init routine (bank 0 0x3587) and log $C442/$C440 (scene table/id).
"""
import sys
from pyboy import PyBoy
pb=PyBoy('conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
ev=[]
pb.hook_register(0,0x3587,lambda c:ev.append((pb.frame_count,pb.memory[0xC442],pb.memory[0xC440],pb.memory[0xC446])),None)
btn=['a','a','a','start','a','a','b','a']
for f in range(2500):
    if f%12==0: pb.button(btn[(f//12)%8],3)
    pb.tick()
print(len(ev),ev[:20])
pb.stop()
