import sys
from pyboy import PyBoy
SP='/tmp/claude-0/-home-claude/952a715b-2561-5593-aa3b-941e012d4027/scratchpad/'
def load(state,rom='conan.gb'):
    pb=PyBoy(rom,window='null',sound_emulated=False); pb.set_emulation_speed(0)
    with open(state,'rb') as f: pb.load_state(f)
    return pb
if __name__=='__main__':
    pb=load(sys.argv[1]); pb.screen.image.save(SP+sys.argv[2]+'_0.png')
    m=pb.memory; print('C440',m[0xC440],'C442',m[0xC442],'C43F',m[0xC43F])
    pb.stop()
