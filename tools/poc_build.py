"""Proof of concept (v1): replace message 0 of stream 0 by English uppercase text, with a literal-only "LZSS",
relocated to bank 16. Obsolete; superseded by romtool.py + build_patch.py.
"""
import os,sys
from script_io import *
ROM=bytearray(rom)
def eng(s):
    o=bytearray()
    for ch in s:
        if ch==' ': o.append(0)
        elif ch.isdigit(): o.append(0x10+int(ch))
        elif 'A'<=ch<='Z': o.append(0x1a+ord(ch)-65)
        else: o.append({'!':0xca,'?':0xcb,'.':0xcc,'-':0xcd}[ch])
    return bytes(o)
def line(s,term=1): c=eng(s); return bytes([0x80+len(c)])+c+bytes([term])
def lzss_literal(data):
    out=bytearray()
    for i in range(0,len(data),8):
        out.append(0xFF); out+=data[i:i+8]
    return bytes(out)
def build_stream(msgs):
    offs=[0]
    for m in msgs: offs.append(offs[-1]+len(m))
    hdr=bytearray([2*len(offs)])
    for o in offs: hdr+=bytes([o&0xff,o>>8])
    return bytes(hdr)+lzss_literal(b''.join(msgs))
def fix_header(R):
    c=0
    for i in range(0x134,0x14D): c=(c-R[i]-1)&0xff
    R[0x14D]=c
    g=(sum(R)-R[0x14E]-R[0x14F])&0xFFFF
    R[0x14E]=g>>8; R[0x14F]=g&0xFF
def make(path,msg_overrides):
    R=bytearray(ROM)
    R+=bytearray([0xFF])*(0x80000-len(R)); R[0x148]=0x04
    s=load_stream(*stream_entries()[0])
    msgs=list(s['msgs'])
    for k,v in msg_overrides.items(): msgs[k]=v
    blob=build_stream(msgs)
    assert len(blob)<=0x4000
    R[0x40000:0x40000+len(blob)]=blob
    R[TABLE:TABLE+3]=bytes([0x10,0x00,0x40])
    fix_header(R); open(path,'wb').write(R); return len(blob)
if __name__=="__main__":
    m0=line("UNCLE AND ME")+line("GOT AN")+line("INVITATION!",0x0c)+line("TO A NEW")+line("AMUSEMENT")+line("PARK!",0x0d)
    n=make('poc1.gb',{0:m0}); print("stream bytes",n,"msg0",m0.hex(' '))
