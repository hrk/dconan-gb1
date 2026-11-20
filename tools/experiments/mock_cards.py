import sys
from shot_state import load,SP
from PIL import Image
from fonttool import GLYPHS, CODES
A='/mnt/user-data/attachments/952a715b-2561-5593-aa3b-941e012d4027/'
def glyph(ch):
    rows=GLYPHS.get(ch)
    if rows is None:  # capitals/digits: take from original ROM font via tiles
        raise KeyError(ch)
    return rows
R=open('conan.gb','rb').read()
FONT=15*0x4000+(0x7529-0x4000)
def cap(ch):
    code=CODES[ch]; idx=R[0x26AF+code]; o=FONT+idx*16
    return [[((R[o+2*y+1]>>(7-x))&1)<<1|((R[o+2*y]>>(7-x))&1) for x in range(8)] for y in range(8)]
def draw(im,col,row,text,tall=True):
    px=im.load()
    for i,ch in enumerate(text):
        if ch==' ': continue
        g=cap(ch)
        for y in range(8):
            for x in range(8):
                if g[y][x]==3:                      # black in the font -> white on the card
                    for dy in ((2*y,2*y+1) if tall else (y,)):
                        px[col*8+i*8+x,row*8+dy]=(255,255,255)
def blank(im,c0,r0,c1,r1):
    px=im.load()
    for y in range(r0*8,r1*8):
        for x in range(c0*8,c1*8): px[x,y]=(0,0,0)
def card(state,btn,l1,l2,l3,name):
    pb=load(A+state); pb.button(btn,6)
    for _ in range(450): pb.tick()
    im=pb.screen.image.convert('RGB').copy(); pb.stop()
    blank(im,4,6,16,16)
    draw(im,4+(12-len(l1))//2,7,l1); draw(im,4+(12-len(l2))//2,10,l2); draw(im,4+(12-len(l3))//2,13,l3)
    im.save(SP+name); return im
a=card('d86da84c-entring_horror_house.left.state','right','HORROR','HOUSE','MURDER CASE','m1.png')
b=card('49549a2c-entering_giant_maze.left.state','down','GIANT','MAZE','MURDER CASE','m2.png')
c=card('05921570-entering_jet_coaster.left.state','down','JET','COASTER','MURDER CASE','m3.png')
W=Image.new('RGB',(3*170,144),'white')
for i,im in enumerate((a,b,c)): W.paste(im,(i*170,0))
W.resize((W.width*2,W.height*2),Image.NEAREST).save('/mnt/user-data/outputs/mockup_case_cards.png')
