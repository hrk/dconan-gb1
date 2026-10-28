#!/usr/bin/env python3
"""ROM build helpers: LZSS encoder (matches the game's decoder), stream packer, header fixer."""
from lzss import lzss_decode, N, R0
MAXLEN=18; MINLEN=3
def lzss_encode(data):
    """Okumura-style LZSS: 2048 ring, write ptr starts at 2030, flag bit1=literal.
    Only references already-written data, distance <=2047 (never relies on ring init fill)."""
    out=bytearray(); n=len(data); i=0
    # hash chains over 3-byte prefixes
    head={}; 
    def key(p): return data[p:p+3]
    items=[]  # (is_lit, bytes)
    while i<n:
        best_len=0; best_dist=0
        if i+MINLEN<=n:
            cand=head.get(key(i),())
            for p in reversed(cand):
                d=i-p
                if d>N-1: break
                l=0
                while l<MAXLEN and i+l<n and data[p+l]==data[i+l]: l+=1   # byte-wise: overlap allowed
                if l>best_len:
                    best_len=l; best_dist=d
                    if l==MAXLEN: break
        step=best_len if best_len>=MINLEN else 1
        if best_len>=MINLEN:
            pos=(R0+i-best_dist)%N        # absolute ring position of the source
            items.append((False,bytes([pos&0xFF,((pos>>8)<<4)|(best_len-MINLEN)])))
        else:
            items.append((True,bytes([data[i]])))
        for k in range(step):
            if i+k+MINLEN<=n: head.setdefault(key(i+k),[]).append(i+k)
        i+=step
    for g in range(0,len(items),8):
        grp=items[g:g+8]; flag=0
        for b,(lit,_) in enumerate(grp):
            if lit: flag|=1<<b
        out.append(flag)
        for _,by in grp: out+=by
    return bytes(out)
def build_stream(msgs):
    offs=[0]
    for m in msgs: offs.append(offs[-1]+len(m))
    assert offs[-1]<0x10000
    hdr=bytearray([2*len(offs)])
    assert hdr[0]<=0xFE, "too many messages for 1-byte table size"
    for o in offs: hdr+=bytes([o&0xff,o>>8])
    return bytes(hdr)+lzss_encode(b''.join(msgs))
def fix_header(R):
    c=0
    for i in range(0x134,0x14D): c=(c-R[i]-1)&0xff
    R[0x14D]=c
    g=(sum(R)-R[0x14E]-R[0x14F])&0xFFFF
    R[0x14E]=g>>8; R[0x14F]=g&0xFF
def build_rom(orig, streams, table_off=0x1c613, first_bank=16, nbanks_total=32):
    """streams: list of list[bytes] (messages). Packs into banks first_bank.. and repoints table."""
    R=bytearray(orig); R+=bytearray(nbanks_total*0x4000-len(R))   # zero pad (IPS-friendly)
    codes={0x02:0x00,0x04:0x01,0x08:0x02,0x10:0x03,0x20:0x04,0x40:0x05}  # banks->0x148
    R[0x148]={2:0,4:1,8:2,16:3,32:4,64:5}[nbanks_total]
    bank=first_bank; off=0; placed=[]
    for i,msgs in enumerate(streams):
        blob=build_stream(msgs)
        if off+len(blob)>0x4000: bank+=1; off=0
        assert bank<nbanks_total and len(blob)<=0x4000,"out of space"
        R[bank*0x4000+off:bank*0x4000+off+len(blob)]=blob
        R[table_off+3*i:table_off+3*i+3]=bytes([bank,(0x4000+off)&0xff,(0x4000+off)>>8])
        placed.append((bank,0x4000+off,len(blob)))
        off+=len(blob)
    fix_header(R); return R,placed
