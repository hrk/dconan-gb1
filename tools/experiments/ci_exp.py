"""Hook the metatile expander (bank0 0x0E43) during a poster switch and print the map/table pointers used."""
import sys
from pyboy import PyBoy
from st2sm import to_sm
pb=PyBoy('conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(sys.argv[1] if len(sys.argv)>1 else 'shots/ci_ready.state','rb'))
rom=open('conan.gb','rb').read()
g=to_sm(pb,rom,pb.memory[0xC01D])
calls=[]
def h(s):
    hl=(s.R[4]<<8)|s.R[5]
    w=s.wram
    calls.append((hl,s.hram[0x7A],w[0x26B]|w[0x26C]<<8,w[0x26D],w[0x26E]))
g.hooks={0x0E43:h}
bits={'a':0x10,'right':1,'down':8}
f=g.frame
def press(k,n=40):
    global f
    g.buttons=bits[k]; f+=6; g.run(f); g.buttons=0; f+=n; g.run(f)
press('down')
for _ in range(5): press('right')
calls.clear(); press('a',200)
print('calls',len(calls))
seen=[]
for c in calls:
    k=(c[1],c[2],c[3],c[4])
    if not seen or seen[-1][0]!=k: seen.append([k,c[0],c[0]])
    else: seen[-1][2]=c[0]
for k,a,b in seen: print('bank %d tbl %04X tblbank %d off %d  map %04X..%04X'%(k[0],k[1],k[2],k[3],a,b))
pb.stop()
