import sys,re
from shot_state import load,SP
A='/mnt/user-data/attachments/952a715b-2561-5593-aa3b-941e012d4027/'
R=open('conan.gb','rb').read()
state,btns,frames=sys.argv[1],sys.argv[2],int(sys.argv[3])
pb=load(A+state)
for b in btns.split(','):
    if b: pb.button(b,6)
for f in range(frames): pb.tick()
m=pb.memory
lcdc=m[0xFF40]; base=0x9C00 if lcdc&8 else 0x9800
print('LCDC %02X BGmap %X unsigned=%s WX %d WY %d SCX %d SCY %d'%(lcdc,base,bool(lcdc&0x10),m[0xFF4B],m[0xFF4A],m[0xFF43],m[0xFF42]))
sx,sy=m[0xFF43]//8,m[0xFF42]//8
tm=[[m[base+((r+sy)%32)*32+(c+sx)%32] for c in range(20)] for r in range(18)]
for r in range(18): print(' '.join('%02X'%x for x in tm[r]))
v=bytes(m[0x8000:0x9800])
def vo(t): return t*16 if lcdc&0x10 else (0x1000+t*16 if t<0x80 else 0x800+(t-0x80)*16)
print('OAM:',[(m[0xFE00+i*4],m[0xFE00+i*4+1],m[0xFE00+i*4+2],m[0xFE00+i*4+3]) for i in range(40) if 0<m[0xFE00+i*4]<160][:20])
ids=sorted({x for row in tm for x in row})
for t in ids:
    ch=v[vo(t):vo(t)+16]
    if ch==bytes(16): continue
    occ=[x.start() for x in re.finditer(re.escape(ch),R)]
    print('%02X'%t,[hex(o) for o in occ][:4],len(occ))
pb.stop()
