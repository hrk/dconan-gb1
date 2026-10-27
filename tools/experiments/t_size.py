import sys
from poc_build import *
from pyboy import PyBoy
from PIL import Image
def msg_of_size(total):
    """lines of 12 chars (14 bytes) 3 per page; remainder handled exactly"""
    k,r=divmod(total,14)
    if r==0: lines=[12]*k
    elif r>=3: lines=[12]*k+[r-2]
    else: lines=[12]*(k-1)+[5,5+r]
    # build
    out=b'';n=len(lines)
    for i,L in enumerate(lines):
        pg=i//3+1; ln=i%3+1
        txt=("P%dL%d "%(pg,ln)+"ABCDEFGHIJKL")[:L]
        term=0x0d if i==n-1 else (0x0c if ln==3 else 1)
        out+=line(txt,term)
    return out,n
def shot(rom,npages):
    pb=PyBoy(rom,window='null'); pb.set_emulation_speed(0)
    for i in range(900): pb.tick()
    for n in range(4):
        pb.button('start')
        for _ in range(150): pb.tick()
    res=[]
    for p in range(npages):
        for _ in range(140): pb.tick()
        res.append(pb.screen.image.convert('RGB').crop((0,88,160,144)).copy())
        pb.button('a',delay=3)
        for _ in range(10): pb.tick()
    pb.stop(save=False); return res
if __name__=="__main__":
    sizes=[int(x) for x in sys.argv[1:]]
    rows=[]
    for sz in sizes:
        m,n=msg_of_size(sz); assert len(m)==sz,(len(m),sz)
        make('poc_s.gb',{0:m}); pages=(n+2)//3
        shots=shot('poc_s.gb',pages)
        print("size",sz,"lines",n,"pages",pages)
        rows.append((sz,shots))
    W,H=160,56; maxp=max(len(s) for _,s in rows)
    sheet=Image.new('RGB',(W*maxp,H*len(rows)),(255,0,255))
    for r,(sz,s) in enumerate(rows):
        for i,im in enumerate(s): sheet.paste(im,(i*W,r*H))
    sheet.save('sizes.png'); print(sheet.size)
