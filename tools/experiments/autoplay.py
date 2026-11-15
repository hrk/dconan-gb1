"""Blind A/start/B button-masher on a ROM; saves contact sheets of every distinct screen reached.
usage: python3 autoplay.py rom.gb out_prefix frames
"""
import sys, hashlib
from pyboy import PyBoy
from PIL import Image
rom,pre,frames=sys.argv[1],sys.argv[2],int(sys.argv[3])
pb=PyBoy(rom,window='null',sound_emulated=False)
pb.set_emulation_speed(0)
seen={}; shots=[]
btn=['a','a','a','start','a','a','b','a']
for f in range(frames):
    if f%12==0: pb.button(btn[(f//12)%len(btn)],3)
    pb.tick()
    if f%60==0:
        im=pb.screen.image.convert('L')
        h=hashlib.md5(im.tobytes()).hexdigest()
        if h not in seen:
            seen[h]=f; shots.append((f,im))
print(len(shots),'distinct screens')
# contact sheets of distinct screens
cols=6
import math
n=len(shots)
for part in range(0,n,24):
    chunk=shots[part:part+24]
    W=Image.new('L',(cols*165,((len(chunk)+cols-1)//cols)*149),255)
    for i,(f,im) in enumerate(chunk):
        W.paste(im,((i%cols)*165,(i//cols)*149))
    W.save('%s_auto%d.png'%(pre,part//24))
    print('sheet',part//24,[f for f,_ in chunk])
pb.stop()
