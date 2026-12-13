import sys
from pyboy import PyBoy
S='/mnt/user-data/uploads/17da0bba-jc_10_cipher.left.state'
rom=sys.argv[1]; tag=sys.argv[2]
pb=PyBoy(rom,window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(S,'rb'))
m=pb.memory
def run(n):
    for _ in range(n): pb.tick()
def press(k,n=40):
    pb.button_press(k); run(6); pb.button_release(k); run(n)
for i in range(12):
    press('a',70)
run(360); pb.screen.image.save('shots/%s_p1.png'%tag)
# solution path: positions list -> moves
sys.path.insert(0,'.')
import cipher
pos,txt,_=cipher.solve()
for i,p in enumerate(pos):
    r,c=(p>>4)&7,p&15
    for _ in range(30):
        cr,cc=m[0xC46E],m[0xC46F]
        if cr==255: cr=0
        if (cr,cc)==(r,c): break
        k='down' if cr<r else 'up' if cr>r else 'right' if cc<c else 'left'
        press(k,40)
    press('a',70)
    if i in (1,3): pb.screen.image.save('shots/%s_sw%d.png'%(tag,i))
    print(i,'pos %02X'%p,'poster',m[0xC46D],'cur',m[0xC46E],m[0xC46F],'cnt',m[0xC473:0xC475])
run(120)
pb.screen.image.save('shots/%s_full.png'%tag)
print('C475',' '.join('%02X'%m[0xC475+i] for i in range(14)))
print('C48C',' '.join('%02X'%m[0xC48C+i] for i in range(9)))
run(200); pb.screen.image.save('shots/%s_end1.png'%tag)
press('a',200); pb.screen.image.save('shots/%s_end2.png'%tag)
pb.stop()
