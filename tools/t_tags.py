"""Test build: render portrait tags {T:aa,bb} for many combinations and make a contact sheet (tags.png).
"""
from romtool import *
from script_io import *
from fonttool import *
from t_font import message
from pyboy import PyBoy
from PIL import Image, ImageDraw
import sys
def run(A,B):
    streams=[load_stream(b,a)['msgs'] for b,a in stream_entries()]
    body=message([["Tag %d,%d"%(A,B)]])
    streams[0][0]=bytes([0x10,A,B,0x11])+body
    R,_=build_rom(bytes(rom),streams); apply_font(R); fix_header(R)
    open('tag_test.gb','wb').write(R)
    pb=PyBoy('tag_test.gb',window='null'); pb.set_emulation_speed(0)
    for i in range(900): pb.tick()
    for n in range(4):
        pb.button('start')
        for _ in range(150): pb.tick()
    for _ in range(160): pb.tick()
    im=pb.screen.image.convert('RGB').copy(); pb.stop(save=False); return im
combos=[(a,0) for a in (0,1,2,3,4,5,7,11,12,17,18,20)]+[(0,1),(0,2),(0,3),(1,1),(1,2),(2,2)]
ims=[run(a,b) for a,b in combos]
W,H=160,144; cols=6; rows=(len(ims)+cols-1)//cols
sheet=Image.new('RGB',(W*cols,H*rows))
for i,im in enumerate(ims): sheet.paste(im,((i%cols)*W,(i//cols)*H))
sheet.save('tags.png'); print(sheet.size,combos)
