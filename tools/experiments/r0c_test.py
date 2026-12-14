import sys
from pyboy import PyBoy
from script_io import REV
def enc(s): return bytes(REV[c] for c in s)
def line(s,t): b=enc(s); return bytes([0x80+len(b)])+b+bytes([t])
CASES={
 'base': None,
 'jp33': line('あいう',1)+line('えおか',1)+line('きくけ',1)+b'\x0c'+line('さしす',1)+line('せそた',1)+line('ちつて',0x0d),
 'pg33': line('あいう',1)+line('えおか',1)+line('きくけ',0x0c)+line('さしす',1)+line('せそた',1)+line('ちつて',0x0d),
 'jp43': line('あいう',1)+line('えおか',1)+line('きくけ',1)+line('なにぬ',1)+b'\x0c'+line('さしす',1)+line('せそた',1)+line('ちつて',0x0d),
 'jp33e': line('あいう',1)+line('えおか',1)+line('きくけ',1)+b'\x0c'+line('さしす',1)+line('せそた',1)+line('ちつて',0x0d),
}
tag=sys.argv[1]; data=CASES[tag]
pb=PyBoy('conan.gb',window='null',sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open('shots/r0c.state','rb')); m=pb.memory
def run(n):
    for _ in range(n): pb.tick()
pb.button_press('left'); run(4); pb.button_release('left')
sig=bytes([0x8a,0x38,0x47,0x36,0x3e,0x61,0x43,0x5a,0xda])
found=None
for f in range(400):
    pb.tick()
    w=bytes(m[0xC000:0xE000]); hits=[j for j in range(len(w)) if w[j:j+len(sig)]==sig]
    if len(hits)>=2: break
print('frame',f,[hex(0xC000+h) for h in hits])
if data:
    for h in hits:
        for k,bb in enumerate(data): m[0xC000+h+k]=bb
shots=[]
for step in range(14):
    run(45); pb.screen.image.save('shots/r0c_%s_%02d.png'%(tag,step))
    if step in (5,9): pb.button_press('a'); run(6); pb.button_release('a')
pb.stop()
