from romtool import *
from script_io import *
from lzss import lzss_decode
orig=bytes(rom)
streams=[load_stream(b,a)['msgs'] for b,a in stream_entries()]
R,placed=build_rom(orig,streams)
open('ident.gb','wb').write(R)
print("banks used:",sorted(set(p[0] for p in placed)),"total new bytes",sum(p[2] for p in placed))
# verify straight from new ROM image with my own decoder, using ITS table
ok=0
for i,(b,a) in enumerate(placed and [(p[0],p[1]) for p in placed]):
    assert R[0x1c613+3*i]==b and (R[0x1c614+3*i]|R[0x1c615+3*i]<<8)==a
    base=b*0x4000+a-0x4000; S=R[base]
    w=[R[base+1+k]|R[base+2+k]<<8 for k in range(0,S,2)]
    out,_=lzss_decode(R,base+1+S,w[-1])
    assert [bytes(out[w[k]:w[k+1]]) for k in range(len(w)-1)]==[bytes(m) for m in streams[i]]
    ok+=1
print(ok,"streams verified from rebuilt ROM image; header chk %02x global %02x%02x"%(R[0x14d],R[0x14e],R[0x14f]))
