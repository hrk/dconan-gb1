"""Cipher puzzle: which code runs only when a button is pressed? usage: ci_pctrace.py "right,a" (presses from shots/ci_ready.state)
prints address ranges (bank:start-end) executed in the 40 frames after the last press but not during 40 idle frames."""
import sys
from pyboy import PyBoy
from st2sm import to_sm
seq = sys.argv[1].split(',')
pb = PyBoy('conan.gb', window='null', sound_emulated=False); pb.set_emulation_speed(0)
pb.load_state(open('shots/ci_ready.state', 'rb'))
rom = open('conan.gb', 'rb').read()
pc = pb.register_file.PC; mem = bytes(pb.memory[pc:pc + 12]); bank = 1
if pc >= 0x4000:
    for b in range(1, 16):
        if rom[b*0x4000+pc-0x4000:b*0x4000+pc-0x4000+12] == mem: bank = b; break
g = to_sm(pb, rom, bank)
cur = set()
class H(dict):
    def __bool__(s): return True
    def __contains__(s, k): return True
    def __getitem__(s, k):
        def f(st): cur.add((st.lo5 if k >= 0x4000 else 0, k))
        return f
g.hooks = H()
bits = {'a': 0x10, 'b': 0x20, 'right': 1, 'left': 2, 'up': 4, 'down': 8, 'start': 0x80, 'select': 0x40}
f = g.frame
def idle(n=40):
    global f
    f += n; g.run(f)
idle(30)
for k in seq[:-1]:
    g.buttons = bits[k]; f += 6; g.run(f); g.buttons = 0; idle(40)
cur.clear(); idle(40); base = set(cur)
cur.clear()
g.buttons = bits[seq[-1]]; f += 6; g.run(f); g.buttons = 0; idle(40)
new = sorted(cur - base)
rng = []
for b, p in new:
    if rng and rng[-1][0] == b and p - rng[-1][2] <= 3: rng[-1][2] = p
    else: rng.append([b, p, p])
for b, s, e in rng: print('bank %d  %04X-%04X' % (b, s, e))
print('C46E/F', g.wram[0x46E], g.wram[0x46F])
pb.stop()
