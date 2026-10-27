import sys
from pyboy import PyBoy
from PIL import Image
rom=sys.argv[1]; npages=int(sys.argv[2]); out=sys.argv[3]
pb=PyBoy(rom,window='null'); pb.set_emulation_speed(0)
for i in range(900): pb.tick()
for n in range(4):
    pb.button('start')
    for _ in range(150): pb.tick()
shots=[]
for p in range(npages):
    for _ in range(140): pb.tick()      # let typewriter finish
    shots.append(pb.screen.image.convert('RGB').crop((0,88,160,144)).copy())
    pb.button('a',delay=3)
    for _ in range(10): pb.tick()
cols=4; W,H=160,56
rows=(len(shots)+cols-1)//cols
sheet=Image.new('RGB',(W*cols*2,H*rows*2),(200,200,200))
for i,s in enumerate(shots): sheet.paste(s.resize((W*2,H*2),Image.NEAREST),((i%cols)*W*2,(i//cols)*H*2))
sheet.save(out); print(sheet.size)
