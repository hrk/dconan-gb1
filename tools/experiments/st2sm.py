"""Load a PyBoy save state (original ROM) into the sm83 tracer. Finds the ROM bank by trial."""
import sys
from sm83 import GB
from shot_state import load
def to_sm(pb, rom, bank):
    m=pb.memory; g=GB(rom)
    g.vram[:]=bytes(m[0x8000:0xA000]); g.wram[:]=bytes(m[0xC000:0xE000]); g.oam[:]=bytes(m[0xFE00:0xFEA0])
    g.io[:]=bytes(m[0xFF00:0xFF80]); g.hram[:]=bytes(m[0xFF80:0x10000])
    r=pb.register_file
    g.R=[r.B,r.C,r.D,r.E,r.HL>>8,r.HL&255,0,r.A]; g.F=r.F&0xF0; g.sp=r.SP; g.pcreg=r.PC
    g.ime=True; g.halted=False; g.ei=0
    g.lo5=bank; g.hi2=0; g._bank()
    return g
