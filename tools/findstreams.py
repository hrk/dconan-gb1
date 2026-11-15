"""Stream discovery, pass 1: strict scan for LZSS blocks whose decoded messages parse as dialogue.
"""
from lzss import lzss_decode
import os
ROM_PATH=os.environ.get('CONAN_ROM','conan.gb')
rom=open(ROM_PATH,'rb').read()
def parse_ok(m):
    """strict-ish check: message = sequence of ctl tags / lines, must end with 0x0d"""
    i=0;n=len(m);lines=0
    while i<n:
        h=m[i]
        if h>=0x80:
            L=h-0x80
            if i+1+L>=n: return False
            t=m[i+1+L]
            if t not in (1,0x0c,0x0d): return False
            lines+=1; i+=L+2
            if t==0x0d: return i==n
        elif h==0x10:
            if i+3>=n or m[i+3]!=0x11: return False
            i+=4
        elif h in (0x0d,0x0c,0x01):
            i+=1
            if h==0x0d: return i==n
        else:
            return False
    return False
found=[]
for b in range(1,16):
    base=b*0x4000
    for o in range(0,0x4000-8):
        S=rom[base+o]
        if S<4 or S%2 or S>0xFE: continue
        if o+1+S>=0x4000: continue
        w=[rom[base+o+1+i]|rom[base+o+2+i]<<8 for i in range(0,S,2)]
        if w[0]!=0 or any(w[i]>=w[i+1] for i in range(len(w)-1)): continue
        total=w[-1]
        if total>0x4000 or total<8: continue
        try: out,e=lzss_decode(rom,base+o+1+S,total)
        except IndexError: continue
        ok=sum(1 for i in range(len(w)-1) if parse_ok(out[w[i]:w[i+1]]))
        if ok>=len(w)-1-max(1,len(w)//10):
            found.append((b,o,len(w)-1,total,e-base,ok))
for f in found: print("bank %d off %04x: %d msgs, %d bytes decoded, stream ends @%04x, %d valid"%(f[0],0x4000+f[1],f[2],f[3],0x4000+f[4],f[5]))
print(len(found),"streams")
