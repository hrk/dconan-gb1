from sm83 import GB
import collections
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
g.wlog=[]; g.wlo=0xDD00; g.whi=0xDD60
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+50)
c=collections.Counter((pc,b) for f,pc,b,a,v in g.wlog)
print(len(g.wlog),"writes")
for (pc,b),n in c.most_common(): 
    ads=sorted(set(a for f,p,bb,a,v in g.wlog if p==pc and bb==b))
    fr=sorted(set(f for f,p,bb,a,v in g.wlog if p==pc and bb==b))
    print("pc %04x bank %d n=%d addrs %04x-%04x frames %d-%d"%(pc,b,n,ads[0],ads[-1],fr[0],fr[-1]))
