"""Script stream I/O: reads the master stream table (0x1C613), decodes streams, tokenizes messages losslessly
(line / tag / c12 / raw) and converts between tokens and bytes. Needs CONAN_ROM (default ./conan.gb)."""
from lzss import lzss_decode
import os
ROM_PATH=os.environ.get('CONAN_ROM','conan.gb')
rom=open(ROM_PATH,'rb').read()
TABLE=0x1c613; NSTREAMS=37
def stream_entries():
    return [(rom[TABLE+3*i], rom[TABLE+3*i+1]|rom[TABLE+3*i+2]<<8) for i in range(NSTREAMS)]
def load_stream(bank,addr):
    base=bank*0x4000+(addr-0x4000)
    S=rom[base]
    w=[rom[base+1+i]|rom[base+2+i]<<8 for i in range(0,S,2)]
    out,e=lzss_decode(rom,base+1+S,w[-1])
    return dict(bank=bank,addr=addr,table=w,out=out,end=e,msgs=[out[w[i]:w[i+1]] for i in range(len(w)-1)],hdr=S)

# ---------------- message tokenizer / text format ----------------
from chartab import CH
REV={}
for k,v in CH.items():
    if v not in REV and len(v)==1 and k>=0x10: REV[v]=k   # first code wins (voiced kana unique)
REV[' ']=0x00
def tokenize(m):
    """message bytes -> list of tokens; lossless"""
    t=[];i=0;n=len(m)
    while i<n:
        h=m[i]
        if h>=0x80 and i+1+(h-0x80)<n and m[i+1+(h-0x80)]<0x10:
            L=h-0x80; t.append(('line',bytes(m[i+1:i+1+L]),m[i+1+L])); i+=L+2
        elif h==0x10 and i+3<n and m[i+3]==0x11:
            t.append(('tag',m[i+1],m[i+2])); i+=4
        elif h==0x12 and i+1<n:
            t.append(('c12',m[i+1])); i+=2
        else:
            t.append(('raw',h)); i+=1
    return t
def detokenize(tokens):
    o=bytearray()
    for k in tokens:
        if k[0]=='line': o.append(0x80+len(k[1])); o+=k[1]; o.append(k[2])
        elif k[0]=='tag': o+=bytes([0x10,k[1],k[2],0x11])
        elif k[0]=='c12': o+=bytes([0x12,k[1]])
        else: o.append(k[1])
    return bytes(o)
def chars_to_str(b):
    return ''.join(CH.get(c,'{%02X}'%c) for c in b)
def str_to_chars(s):
    out=bytearray();i=0
    while i<len(s):
        if s[i]=='{':
            j=s.index('}',i); out.append(int(s[i+1:j],16)); i=j+1
        else:
            out.append(REV[s[i]]); i+=1
    return bytes(out)
def tokens_to_text(tokens):
    lines=[]
    for k in tokens:
        if k[0]=='line': lines.append(chars_to_str(k[1])+'{%02X}'%k[2])
        elif k[0]=='tag': lines.append('{T:%02X,%02X}'%(k[1],k[2]))
        elif k[0]=='c12': lines.append('{C:%02X}'%k[1])
        else: lines.append('{R:%02X}'%k[1])
    return lines
