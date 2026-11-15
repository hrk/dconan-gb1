"""Stream discovery, pass 2: scans banks 1-15 for [size][offset table][LZSS] blocks and chains them.
Used once to find all 37 script streams (the result is the table at 0x1C613). Needs CONAN_ROM.
"""
from lzss import lzss_decode
import json
import os
ROM_PATH=os.environ.get('CONAN_ROM','conan.gb')
rom=open(ROM_PATH,'rb').read()
def parse_stats(m):
    i=0;n=len(m);good=0
    while i<n:
        h=m[i]
        if h>=0x80:
            L=h-0x80
            if i+1+L<n and m[i+1+L]<0x10: i+=L+2; good+=1
            else: return good,False
        elif h==0x10 and i+3<n and m[i+3]==0x11: i+=4
        elif h==0x12 and i+1<n: i+=2
        elif h<0x10: i+=1
        else: return good,False
    return good,True
def try_stream(base,o):
    S=rom[base+o]
    if S<4 or S%2 or S>0xFE or o+1+S>=0x4000: return None
    w=[rom[base+o+1+i]|rom[base+o+2+i]<<8 for i in range(0,S,2)]
    if w[0]!=0 or any(w[i]>=w[i+1] for i in range(len(w)-1)) or w[-1]>0x4000: return None
    try: out,e=lzss_decode(rom,base+o+1+S,w[-1])
    except IndexError: return None
    msgs=[out[w[i]:w[i+1]] for i in range(len(w)-1)]
    okc=sum(1 for m in msgs if parse_stats(m)[1])
    return dict(table=w,out=out,end=e-base,ok=okc,n=len(msgs))
if __name__=='__main__':
    allst=[]
    for b in range(1,16):
        base=b*0x4000
        seen=set()
        for start in range(0,0x4000-8):
            if start in seen: continue
            st=try_stream(base,start)
            if not st or st['ok']<0.6*st['n']: continue
            # chain
            o=start
            while True:
                seen.add(o)
                st=try_stream(base,o)
                if not st or st['ok']<0.5*st['n']: break
                st['bank']=b; st['off']=o; allst.append(st)
                o=st['end']
                if o>=0x4000-8: break
    print("streams:",len(allst))
    for s in allst: print("bank %2d @%04x-%04x  %2d msgs  %5d bytes  ok %d/%d"%(s['bank'],0x4000+s['off'],0x4000+s['end'],s['n'],len(s['out']),s['ok'],s['n']))
    import pickle; pickle.dump(allst,open('streams.pkl','wb'))
