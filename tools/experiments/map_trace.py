"""Trace writes to the BG map / tile data while the map screen builds (original ROM).
usage: map_trace.py state [bgaddr_hex]"""
import sys
from pyboy import PyBoy
from st2sm import to_sm
st = sys.argv[1]
pb = PyBoy('conan.gb', window='null', sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open(st, 'rb'))
rom = open('conan.gb', 'rb').read()
pc = pb.register_file.PC
mem = bytes(pb.memory[pc:pc + 12]) if pc >= 0x4000 else None
bank = 1
if mem:
    for b in range(1, 16):
        o = b * 0x4000 + pc - 0x4000
        if rom[o:o + 12] == mem: bank = b; break
print('PC %04X bank %d' % (pc, bank))
g = to_sm(pb, rom, bank)
g.vlog = []; g.buttons = 0
f0 = g.frame
def feed():
    pass
# press A for 6 frames then release
g.buttons = 0x10
g.run(f0 + 6)
g.buttons = 0
g.run(f0 + 400)
vl = g.vlog
print('vram writes', len(vl))
# group by (pc, bank) and address ranges
from collections import defaultdict
grp = defaultdict(list)
for fr, p, bk, a, v in vl: grp[(p, bk)].append((a, v))
for (p, bk), l in sorted(grp.items(), key=lambda kv: kv[1][0][0]):
    addrs = [a for a, v in l]
    print('pc %04X bank %2d  n=%4d  addr %04X..%04X' % (p, bk, len(l), min(addrs), max(addrs)))
import pickle; pickle.dump(vl, open('shots/%s_vlog.pkl' % st.split('/')[-1][:12], 'wb'))
pb.stop()
