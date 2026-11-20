import sys,io
from shot_state import load,SP
from PIL import Image
A='/mnt/user-data/attachments/952a715b-2561-5593-aa3b-941e012d4027/'
name,state,btns,frames=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
pb=load(A+state)
pb.screen.image.save(SP+name+'_s.png')
for b in btns.split(','):
    if b: pb.button(b,6)
shots=[]
for f in range(frames):
    pb.tick()
    if f%30==0: shots.append(pb.screen.image.copy())
n=len(shots); cols=6
W=Image.new('RGB',(cols*165,((n+cols-1)//cols)*149),'white')
for i,im in enumerate(shots): W.paste(im.convert('RGB'),((i%cols)*165,(i//cols)*149))
W.save(SP+name+'_sheet.png'); print(n)
m=pb.memory
print('C440',m[0xC440],'C442',m[0xC442],'LCDC %02X'%m[0xFF40])
import pickle; 
st=io.BytesIO(); pb.save_state(st); open(SP+name+'.state','wb').write(st.getvalue())
pb.stop()
