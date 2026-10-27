from sm83 import GB
rom=open('conan.gb','rb').read()
g=GB(rom)
events=[]
def hook(s):
    q=0xC19C
    n=s.rb(q); q+=1
    ents=[]
    for i in range(n):
        d=s.rb(q)|(s.rb(q+1)<<8); src=s.rb(q+2)|(s.rb(q+3)<<8); ents.append((d,src)); q+=4
    # NOTE: layout per disassembly: B=count; then E,D,srcLo,srcHi
    events.append((s.frame,n,ents))
g.hooks[0x0346]=hook
g.run(900)
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+300)
print(len(events),"calls")
for f,n,ents in events:
    print("frame",f,"count",n)
    # coalesce contiguous
    for d,src in ents[:12]: print("   dest %04x src %04x"%(d,src))
    if len(ents)>12: print("   ...",len(ents)-12,"more")
