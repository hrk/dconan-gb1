from sm83 import GB
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
log=[]
def hook(s):
    hl=(s.R[4]<<8)|s.R[5]; bc=(s.R[0]<<8)|s.R[1]
    log.append((s.frame,s.rombank,hl,bc,s.rb((hl+bc)&0xffff)))
g.hooks[0x2127]=hook   # before ADD HL,BC : HL=base, BC=offset
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+400)
print(len(log))
for e in log[:50]: print("frame %d bank %d HL=%04x BC=%04x byte@=%02x"%e)
