"""Scan the ROM for runs of valid text codes that look like kana: finds non-dialogue strings (menus etc.).
"""
from chartab import CH
R=open('conan.gb','rb').read()[:0x40000]
valid=set(CH)-{0}
kana=lambda b:0x34<=b<=0xd9 or b in(0xca,0xcb,0xcc,0xcd,0xce)
i=0
while i<len(R):
    j=i
    while j<len(R) and R[j] in valid|{0}: j+=1
    seg=R[i:j]
    if len(seg)>=4:
        k=sum(kana(b) for b in seg)
        if k>=len(seg)*0.85 and k>=4 and R[i] != 0:
            print('%05X b%d len%d %s'%(i,i//0x4000,len(seg),''.join(CH[b] for b in seg)))
    i=j+1
