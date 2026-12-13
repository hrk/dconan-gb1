"""Select '!' of poster 1 (row 2, col 6) from shots/ci_ready.state and log VRAM/WRAM writes of poster-2 glyph ids."""
from pyboy import PyBoy
from st2sm import to_sm
pb=PyBoy('conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open('shots/ci_ready.state','rb'))
rom=open('conan.gb','rb').read()
bank=pb.memory[0xC01D]
g=to_sm(pb,rom,bank); g.vlog=[]; g.wlog=[]; g.wlo,g.whi=0xC000,0xDFFF
bits={'a':0x10,'right':1,'down':8}
f=g.frame
def press(k,n=40):
    global f
    g.buttons=bits[k]; f+=6; g.run(f); g.buttons=0; f+=n; g.run(f)
for _ in range(2): press('right') if False else None
press('down'); 
for _ in range(5): press('right')
print('cursor', g.wram[0x46E], g.wram[0x46F])
g.vlog.clear(); g.wlog.clear()
press('a',120)
print('poster flag C46D', g.wram[0x46D], 'C283', g.wram[0x283])
from collections import defaultdict
grp=defaultdict(list)
for fr,p,bk,a,v in g.vlog: grp[(p,bk)].append((a,v))
for k,l in grp.items(): print('vram pc %04X bank %2d n=%d %04X..%04X'%(k[0],k[1],len(l),min(a for a,v in l),max(a for a,v in l)))
w=defaultdict(list)
for fr,p,bk,a,v in g.wlog: w[(p,bk)].append((a,v))
for k,l in w.items():
    if len(l)>10: print('wram pc %04X bank %2d n=%d %04X..%04X'%(k[0],k[1],len(l),min(a for a,v in l),max(a for a,v in l)))
D=[(fr,p,bk,a,v) for fr,p,bk,a,v in g.wlog if 0xD000<=a<=0xD3FF]
print('D000 writes',len(D))
seen=set()
for fr,p,bk,a,v in D:
    if (p,bk) not in seen: seen.add((p,bk)); print('first write pc %04X bank %d addr %04X val %02X'%(p,bk,a,v))
print([('%04X'%a,'%02X'%v) for fr,p,bk,a,v in D[:60]])
pb.stop()
