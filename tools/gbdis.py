#!/usr/bin/env python3
"""Compact SM83 disassembler. Usage: dis.py rom bank addr [len]"""
import sys

R8 = ["B", "C", "D", "E", "H", "L", "(HL)", "A"]
R16 = ["BC", "DE", "HL", "SP"]
R16S = ["BC", "DE", "HL", "AF"]
CC = ["NZ", "Z", "NC", "C"]
ALU = ["ADD A,", "ADC A,", "SUB ", "SBC A,", "AND ", "XOR ", "OR ", "CP "]
ROT = ["RLC", "RRC", "RL", "RR", "SLA", "SRA", "SWAP", "SRL"]


def dis1(rd, pc):
    """rd(addr)->byte. returns (text, length)"""
    op = rd(pc)
    b1 = rd(pc + 1)
    b2 = rd(pc + 2)
    nn = b1 | (b2 << 8)
    x, y, z = op >> 6, (op >> 3) & 7, op & 7
    sg = b1 - 256 if b1 & 0x80 else b1
    if x == 1:
        return ("HALT", 1) if op == 0x76 else ("LD %s,%s" % (R8[y], R8[z]), 1)
    if x == 2:
        return (ALU[y] + R8[z], 1)
    if x == 0:
        if z == 0:
            if y == 0: return ("NOP", 1)
            if y == 1: return ("LD ($%04X),SP" % nn, 3)
            if y == 2: return ("STOP", 2)
            if y == 3: return ("JR $%04X" % ((pc + 2 + sg) & 0xFFFF), 2)
            return ("JR %s,$%04X" % (CC[y - 4], (pc + 2 + sg) & 0xFFFF), 2)
        if z == 1:
            if y & 1: return ("ADD HL,%s" % R16[y >> 1], 1)
            return ("LD %s,$%04X" % (R16[y >> 1], nn), 3)
        if z == 2:
            m = ["(BC)", "(DE)", "(HL+)", "(HL-)"][y >> 1]
            return (("LD A,%s" % m) if y & 1 else ("LD %s,A" % m), 1)
        if z == 3:
            return (("DEC " if y & 1 else "INC ") + R16[y >> 1], 1)
        if z == 4: return ("INC " + R8[y], 1)
        if z == 5: return ("DEC " + R8[y], 1)
        if z == 6: return ("LD %s,$%02X" % (R8[y], b1), 2)
        return (["RLCA", "RRCA", "RLA", "RRA", "DAA", "CPL", "SCF", "CCF"][y], 1)
    # x==3
    if z == 0:
        if y < 4: return ("RET " + CC[y], 1)
        if y == 4: return ("LDH ($FF%02X),A" % b1, 2)
        if y == 5: return ("ADD SP,%d" % sg, 2)
        if y == 6: return ("LDH A,($FF%02X)" % b1, 2)
        return ("LD HL,SP%+d" % sg, 2)
    if z == 1:
        if not y & 1: return ("POP " + R16S[y >> 1], 1)
        return (["RET", "RETI", "JP HL", "LD SP,HL"][y >> 1], 1)
    if z == 2:
        if y < 4: return ("JP %s,$%04X" % (CC[y], nn), 3)
        if y == 4: return ("LD (C),A", 1)
        if y == 5: return ("LD ($%04X),A" % nn, 3)
        if y == 6: return ("LD A,(C)", 1)
        return ("LD A,($%04X)" % nn, 3)
    if z == 3:
        if y == 0: return ("JP $%04X" % nn, 3)
        if y == 1:
            cx, cy, cz = b1 >> 6, (b1 >> 3) & 7, b1 & 7
            if cx == 0: return ("%s %s" % (ROT[cy], R8[cz]), 2)
            return ("%s %d,%s" % (["", "BIT", "RES", "SET"][cx], cy, R8[cz]), 2)
        if y == 6: return ("DI", 1)
        if y == 7: return ("EI", 1)
        return ("db $%02X" % op, 1)
    if z == 4:
        if y < 4: return ("CALL %s,$%04X" % (CC[y], nn), 3)
        return ("db $%02X" % op, 1)
    if z == 5:
        if not y & 1: return ("PUSH " + R16S[y >> 1], 1)
        if y == 1: return ("CALL $%04X" % nn, 3)
        return ("db $%02X" % op, 1)
    if z == 6: return (ALU[y] + "$%02X" % b1, 2)
    return ("RST $%02X" % (y * 8), 1)


def disasm(rom, bank, addr, length):
    def rd(a):
        if a < 0x4000:
            o = a
        else:
            o = bank * 0x4000 + (a - 0x4000)
        return rom[o] if o < len(rom) else 0xFF
    pc = addr
    end = addr + length
    out = []
    while pc < end:
        t, n = dis1(rd, pc)
        raw = " ".join("%02X" % rd(pc + i) for i in range(n))
        out.append("%02X:%04X  %-9s %s" % (bank if pc >= 0x4000 else 0, pc, raw, t))
        pc += n
    return "\n".join(out)


if __name__ == "__main__":
    rom = open(sys.argv[1], "rb").read()
    bank = int(sys.argv[2], 0)
    addr = int(sys.argv[3], 0)
    ln = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0x60
    print(disasm(rom, bank, addr, ln))
