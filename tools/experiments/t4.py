from sm83 import GB
import collections
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
g.wlog=[]; g.wlo=0xC19C; g.whi=0xC1B4
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+250)
c=collections.Counter((pc,b) for f,pc,b,a,v in g.wlog)
for (pc,b),n in c.most_common(): 
    ads=[a for f,p,bb,a,v in g.wlog if p==pc and bb==b]
    print("pc %04x bank %d n=%d addr %04x-%04x"%(pc,b,n,min(ads),max(ads)))
