import sys
from pyboy import PyBoy
pb=PyBoy(sys.argv[1] if len(sys.argv)>1 else 'conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open('shots/ci_ready.state','rb')); m=pb.memory
def run(n):
    for _ in range(n): pb.tick()
def press(b,hold=4,wait=40):
    pb.button_press(b); run(hold); pb.button_release(b); run(wait)
press('down')
for _ in range(5): press('right')
print('cursor row/col',m[0xC46E],m[0xC46F],'poster',m[0xC46D],'C283',m[0xC283])
pb.screen.image.save('shots/ci_p2_before.png')
press('a',4,120)
print('poster',m[0xC46D],'C283',m[0xC283],'count',m[0xC474])
pb.screen.image.save('shots/ci_p2_after.png')
print('SCX',m[0xFF43])
for r in range(7): print(r,' '.join('%02X'%m[0x9800+32*r+c] for c in range(32)))
with open('shots/ci_p2.state','wb') as f: pb.save_state(f)
pb.stop()
