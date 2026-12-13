"""During a poster switch, record for every expanded tile: map byte address, metatile index, tile written."""
import sys, json
from pyboy import PyBoy
from st2sm import to_sm
pb=PyBoy('conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(sys.argv[1],'rb')); rom=open('conan.gb','rb').read()
g=to_sm(pb,rom,pb.memory[0xC01D])
cur={}; out=[]
def h1(s):
    cur['hl']=(s.R[4]<<8)|s.R[5]; cur['b']=s.R[0]; cur['c']=s.R[1]
def h2(s):
    out.append((cur['hl'],cur['b'],cur['c'],s.R[7]))
g.hooks={0x0E43:h1,0x0E6B:h2}
bits={'a':0x10,'right':1,'left':2,'down':8,'up':4}; f=g.frame
def press(k,n=40):
    global f
    g.buttons=bits[k]; f+=6; g.run(f); g.buttons=0; f+=n; g.run(f)
for k in sys.argv[2].split(','): press(k)
out.clear(); press('a',200)
json.dump(out,open(sys.argv[3],'w')); print(len(out))
pb.stop()
