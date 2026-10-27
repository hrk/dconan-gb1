from sm83 import GB
import collections
rom=open('conan.gb','rb').read()
g=GB(rom)
g.wlog=[]; g.wlo=0xC800; g.whi=0xD7FF
g.run(900)
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+100)
c=collections.Counter((pc,b) for f,pc,b,a,v in g.wlog)
print(len(g.wlog),"writes to C800-D7FF")
for (pc,b),n in c.most_common(8):
    ads=[a for f,p,bb,a,v in g.wlog if p==pc and bb==b]; fr=[f for f,p,bb,a,v in g.wlog if p==pc and bb==b]
    print("  pc %04x bank %d n=%d addr %04x-%04x frames %d-%d"%(pc,b,n,min(ads),max(ads),min(fr),max(fr)))
# first writer before the text decompressor (pc 1abf-ish)
first=[(f,pc,b,a,v) for f,pc,b,a,v in g.wlog][:5]; print("first writes:",first)
