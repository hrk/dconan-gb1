from sm83 import GB
import collections
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.wlog=[]; g.wlo=0xC19B; g.whi=0xC1D0
g.run(g.frame+300)
c=collections.Counter((pc,bank) for f,pc,bank,a,v in g.wlog)
print(len(g.wlog),"writes to C19B-C1D0")
for (pc,b),n in c.most_common(12):
    addrs=[a for f,p,bb,a,v in g.wlog if p==pc and bb==b]
    print("  pc %04x bank %d n=%d addr %04x-%04x"%(pc,b,n,min(addrs),max(addrs)))
