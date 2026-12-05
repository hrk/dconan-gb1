import sys
rom=open('conan.gb','rb').read()
def tiles(tag): 
    v=open('shots/%s_vram.bin'%tag,'rb').read(); return v
def ascii_tile(b):
    rows=[]
    for y in range(8):
        lo,hi=b[2*y],b[2*y+1]
        rows.append(''.join('.+*#'[((lo>>(7-x))&1)|(((hi>>(7-x))&1)<<1)] for x in range(8)))
    return rows
def show(v,ids_rows):
    for ids in ids_rows:
        ts=[ascii_tile(v[0x1000+16*i:0x1000+16*i+16]) for i in ids]   # signed: id<0x80 at 0x9000 => vram off 0x1000
        for y in range(8): print(' '.join(t[y] for t in ts))
        print()
hv=tiles('hall'); gv=tiles('gal')
print('HALL row8 ids 26 27 28'); show(hv,[[0x26,0x27,0x28]])
print('GALLERY rows 12/13'); show(gv,[[0x44,0x45,0x46,0x47],[0x48,0x49,0x4A,0x4B]])
for tag,v,ids in(('hall',hv,range(0x20,0x30)),('gal',gv,range(0x34,0x4C))):
    for i in ids:
        b=v[0x1000+16*i:0x1000+16*i+16]
        locs=[hex(o) for o in range(len(rom)) if False]
        p=rom.find(b); 
        print(tag,'%02X'%i,b.hex(),'ROM@',hex(p) if p>=0 else None, ('also %s'%hex(rom.find(b,p+1))) if p>=0 and rom.find(b,p+1)>=0 else '')
