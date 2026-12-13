"""From the user's cipher state press A and log how digit tiles 0x41-0x48 and glyph tiles get written (WRAM writes + expander hook)."""
import sys, json
from pyboy import PyBoy
from st2sm import to_sm
pb=PyBoy('conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open('/mnt/user-data/uploads/17da0bba-jc_10_cipher.left.state','rb')); rom=open('conan.gb','rb').read()
g=to_sm(pb,rom,pb.memory[0xC01D])
g.wlog=[]; g.wlo,g.whi=0xC000,0xDFFF
cur={}; out=[]
def h1(s): cur['hl']=(s.R[4]<<8)|s.R[5]; cur['bank']=s.hram[0x7A]; cur['tb']=(s.wram[0x26B]|s.wram[0x26C]<<8,s.wram[0x26D])
def h2(s): out.append((cur['hl'],cur['bank'],cur['tb'],s.R[7]))
g.hooks={0x0E43:h1,0x0E6B:h2}
f=g.frame; g.run(f+30); g.buttons=0x10; f+=36; g.run(f); g.buttons=0; g.run(f+400)
print('expander tiles',len(out))
dg=[o for o in out if 0x41<=o[3]<=0x48]; print('digit tiles via expander',len(dg))
gl=[o for o in out if 0x29<=o[3]<=0x3E]; print('glyph tiles via expander',len(gl)); 
from collections import Counter
print(Counter((o[1],o[2]) for o in out))
# first writes of tile 0x47 anywhere in WRAM
w=[(fr-f,p,bk,a,v) for fr,p,bk,a,v in g.wlog if v==0x47 and (0xD000<=a<=0xD3FF or 0xC000<=a<=0xCFFF) ]
print(w[:10])
pb.stop()
