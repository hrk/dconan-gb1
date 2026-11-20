"""Experiment: register PyBoy hooks at candidate message-loader addresses and log (stream,message).
Superseded by the 0x191C hook in dualPyBoy.py; kept as a worked example.
"""
import sys
from pyboy import PyBoy
pb=PyBoy(sys.argv[1],window='null',sound_emulated=False)
pb.set_emulation_speed(0)
log=[]
def h1(ctx):
    log.append((ctx,pb.frame_count,pb.memory[0xC2BA],pb.memory[0xC2B9]))
pb.hook_register(0,0x1A17,h1,'open1A17')
pb.hook_register(0,0x1A45,h1,'next1A45')
pb.hook_register(0,0x19EE,h1,'stream19EE')
btn=['a','a','a','start','a','a','b','a']
for f in range(1500):
    if f%12==0: pb.button(btn[(f//12)%len(btn)],3)
    pb.tick()
for l in log[:40]: print(l)
print(len(log))
pb.stop()
