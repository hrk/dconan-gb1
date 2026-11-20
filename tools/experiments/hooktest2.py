"""Experiment: second variant of hooktest.py (other candidate addresses).
"""
import sys
from pyboy import PyBoy
pb=PyBoy(sys.argv[1],window='null',sound_emulated=False)
pb.set_emulation_speed(0)
ev=[]
pb.hook_register(0,0x3752,lambda c:ev.append((pb.frame_count,pb.memory[0xC2BA],pb.memory[0xC2B9])),None)
poll=[];last=None
btn=['a','a','a','start','a','a','b','a']
for f in range(int(sys.argv[2])):
    if f%12==0: pb.button(btn[(f//12)%len(btn)],3)
    pb.tick()
    cur=(pb.memory[0xC2BA],pb.memory[0xC2B9])
    if cur!=last: poll.append(cur); last=cur
print('hook:',[e[1:] for e in ev][:30]); print('poll:',poll[:30]); print(len(ev),len(poll))
pb.stop()
