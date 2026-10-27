from sm83 import GB
import collections
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
g.wlog=[]; g.wlo=0xC0CC; g.whi=0xC0DF
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+200)
c=collections.Counter((pc,b) for f,pc,b,a,v in g.wlog)
for (pc,b),n in c.most_common(): 
    ads=sorted(set(a for f,p,bb,a,v in g.wlog if p==pc and bb==b))
    print("pc %04x bank %d n=%d addrs %s"%(pc,b,n,' '.join('%04x'%a for a in ads[:8])))
