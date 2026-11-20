"""Experiment: poll $C2BA/$C2B9 every frame to log the message sequence (cross-check for the hook).
"""
import sys
from pyboy import PyBoy
pb=PyBoy(sys.argv[1],window='null',sound_emulated=False)
pb.set_emulation_speed(0)
last=None; out=[]
btn=['a','a','a','start','a','a','b','a']
for f in range(2500):
    if f%12==0: pb.button(btn[(f//12)%len(btn)],3)
    pb.tick()
    cur=(pb.memory[0xC2BA],pb.memory[0xC2B9])
    if cur!=last: out.append((f,)+cur); last=cur
print(out[:60]); print(len(out))
pb.stop()
