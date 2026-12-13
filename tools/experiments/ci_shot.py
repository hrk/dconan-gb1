"""Cipher puzzle: load state, optionally press buttons, screenshot. usage: ci_shot.py tag [btn:frames ...]"""
import sys
from pyboy import PyBoy
S='/mnt/user-data/uploads/17da0bba-jc_10_cipher.left.state'
pb=PyBoy(sys.argv[3] if len(sys.argv)>3 else 'conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(S,'rb'))
tag=sys.argv[1]; pb.screen.image.save('shots/%s_0.png'%tag)
pb.button('a')
for i in range(1,5):
    for _ in range(60): pb.tick()
    pb.screen.image.save('shots/%s_%d.png'%(tag,i))
m=pb.memory
print('LCDC %02X'%m[0xFF40])
pb.stop()
