from sm83 import GB
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+(1135-g.frame))
print("frame",g.frame)
for base in (0xDD00,0xDD40):
    print(' '.join('%02x'%g.rb(base+i) for i in range(64)))
print("C2A5..C2B6:",' '.join('%02x'%g.rb(a) for a in range(0xC2A5,0xC2C0)))
