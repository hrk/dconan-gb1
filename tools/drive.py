"""Early check: run the Python emulator (sm83.py) to the first dialogue and compare its VRAM with PyBoy.
"""
from sm83 import GB
import collections
def reach_dialog(rom, log=True):
    g=GB(rom); g.run(900)
    if log: g.vlog=[]
    for n in range(4):
        g.buttons=0x80; g.run(g.frame+3); g.buttons=0
        g.run(g.frame+147)
    g.run(g.frame+300)
    return g
if __name__=="__main__":
    rom=open('conan.gb','rb').read()
    g=reach_dialog(rom)
    ref=open('vram_dialog.bin','rb').read()
    print("VRAM vs pyboy dump diff:",sum(1 for a,b in zip(ref,g.vram[:0x1800]) if a!=b),"frame",g.frame)
    c=collections.Counter((pc,bank) for f,pc,bank,a,v in g.vlog)
    print(len(g.vlog),"VRAM writes; writer PCs:")
    for (pc,bank),n in c.most_common(15):
        addrs=[a for f,p,b,a,v in g.vlog if p==pc and b==bank]
        print("  pc %04x bank %d  n=%d  addr %04x-%04x"%(pc,bank,n,min(addrs),max(addrs)))
