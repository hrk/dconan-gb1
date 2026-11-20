import sys
from shot_state import load,SP
from PIL import Image
A='/mnt/user-data/attachments/952a715b-2561-5593-aa3b-941e012d4027/'
rom=sys.argv[1]
def run(state,btns,frames,shots,rom=rom):
    pb=load(A+state,rom)
    for b in btns: pb.button(b,6)
    out=[]
    for f in range(frames):
        pb.tick()
        if f in shots: out.append(pb.screen.image.convert('RGB').copy())
    pb.stop(); return out
cards=[]
for st,b in (('d86da84c-entring_horror_house.left.state','right'),('49549a2c-entering_giant_maze.left.state','down'),('05921570-entering_jet_coaster.left.state','down')):
    cards+=run(st,[b],460,(200,455))
pw=run('ba0f88ef-pre_password.left.state',['a'],300,(299,))
W=Image.new('RGB',(160*4+30,144*2+10),'white')
for i,im in enumerate(cards): W.paste(im,((i%2)*170+ (i//2)*0 ,0)) if False else None
# layout: row1 = three cards (final), row2 = password + horror mid-typewriter
W=Image.new('RGB',(170*4,300),'white')
final=[cards[1],cards[3],cards[5]]; mid=[cards[0],cards[2],cards[4]]
for i,im in enumerate(final): W.paste(im,(i*170,0))
W.paste(pw[0],(3*170,0))
for i,im in enumerate(mid): W.paste(im,(i*170,150))
W.resize((W.width*2,W.height*2),Image.NEAREST).save(sys.argv[2])
