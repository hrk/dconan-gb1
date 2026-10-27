from sm83 import GB
from script_io import *
import pickle
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
g.wlog=[]; g.wlo=0xDD00; g.whi=0xDD7F       # decompressor output window
ring=[]
# snapshot ring right before the first decode by hooking decoder entry 0x1A63 (first call)
snap={}
def h(s):
    if 'ring' not in snap: snap['ring']=bytes(s.wram[0x0800:0x1000]); snap['f']=s.frame
g.hooks[0x1A63]=h
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
for p in range(20):
    g.run(g.frame+140); g.buttons=0x10; g.run(g.frame+3); g.buttons=0; g.run(g.frame+10)
seq=bytes(v for f,pc,b,a,v in g.wlog if pc in (0x1abf,0x1afe))
print("decoder emitted",len(seq),"bytes; ring snapshot frame",snap['f'])
print("initial ring: distinct values",sorted(set(snap['ring']))[:20],"count of 0x20:",snap['ring'].count(0x20),"zeros:",snap['ring'].count(0))
pickle.dump((seq,snap['ring']),open('game_dec.pkl','wb'))
