import sys
from pyboy import PyBoy
S='/mnt/user-data/uploads/17da0bba-jc_10_cipher.left.state'
pb=PyBoy('conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(S,'rb'))
def run(n):
    for _ in range(n): pb.tick()
for i in range(12):
    pb.button_press('a'); run(4); pb.button_release('a'); run(70)
run(60)
with open('shots/ci_ready.state','wb') as f: pb.save_state(f)
m=pb.memory
print('LCDC %02X'%m[0xFF40])
mp=0x9C00 if m[0xFF40]&8 else 0x9800
for r in range(18): print('%2d'%r,' '.join('%02X'%m[mp+32*r+c] for c in range(20)))
for i in range(40):
    y,x,t,f=[m[0xFE00+4*i+k] for k in range(4)]
    if y: print('OAM',i,y-16,x-8,'%02X'%t,'%02X'%f)
open('shots/ci_vram.bin','wb').write(bytes(m[0x8000:0x9800]))
pb.stop()
