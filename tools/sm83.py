#!/usr/bin/env python3
"""Minimal SM83 (Game Boy) tracing emulator. MBC1 / no-MBC, DMG only.
Purpose: reverse engineering (VRAM-write logging, PC hooks), not accuracy.
"""

PER = (1024, 16, 64, 256)
PAIRS = ((0, 1), (2, 3), (4, 5))


def alu(y, a, v, F):
    if y == 0:
        r = a + v
        return r & 0xFF, (0x80 if not r & 0xFF else 0) | (0x20 if (a & 15) + (v & 15) > 15 else 0) | (0x10 if r > 0xFF else 0)
    if y == 1:
        c = (F >> 4) & 1
        r = a + v + c
        return r & 0xFF, (0x80 if not r & 0xFF else 0) | (0x20 if (a & 15) + (v & 15) + c > 15 else 0) | (0x10 if r > 0xFF else 0)
    if y == 2 or y == 7:
        r = a - v
        F = 0x40 | (0x80 if not r & 0xFF else 0) | (0x20 if (a & 15) < (v & 15) else 0) | (0x10 if r < 0 else 0)
        return (r & 0xFF if y == 2 else a), F
    if y == 3:
        c = (F >> 4) & 1
        r = a - v - c
        return r & 0xFF, 0x40 | (0x80 if not r & 0xFF else 0) | (0x20 if (a & 15) < (v & 15) + c else 0) | (0x10 if r < 0 else 0)
    if y == 4:
        r = a & v
        return r, (0x80 if not r else 0) | 0x20
    if y == 5:
        r = a ^ v
        return r, (0x80 if not r else 0)
    r = a | v
    return r, (0x80 if not r else 0)


def cc_ok(cc, F):
    if cc == 0:
        return not (F & 0x80)
    if cc == 1:
        return bool(F & 0x80)
    if cc == 2:
        return not (F & 0x10)
    return bool(F & 0x10)


class GB:
    def __init__(s, rom):
        s.rom = bytearray(rom) + bytearray(8)
        s.nb = max(2, len(rom) // 0x4000)
        s.vram = bytearray(0x2000)
        s.wram = bytearray(0x2000)
        s.oam = bytearray(0xA0)
        s.hram = bytearray(0x80)
        s.io = bytearray(0x80)
        s.rombank = 1
        s.rombase = 0
        s.lo5 = 1
        s.hi2 = 0
        s.lcd_on = True
        s.cyc = 0
        s.next_ev = 80
        s.stage = 0
        s.last_line = 0
        s.div16 = 0
        s.tacc = 0
        s.frame = 0
        s.buttons = 0
        s.pc = 0
        s.vlog = None
        s.wlog = None
        s.wlo = 0
        s.whi = 0
        s.hooks = {}
        s.R = [0x00, 0x13, 0x00, 0xD8, 0x01, 0x4D, 0, 0x01]
        s.F = 0xB0
        s.sp = 0xFFFE
        s.pcreg = 0x100
        s.ime = False
        s.halted = False
        s.ei = 0
        s.io[0x0F] = 0xE1
        s.io[0x40] = 0x91
        s.io[0x47] = 0xFC
        s.io[0x41] = 0x85

    # ---- memory ----
    def rb(s, a):
        if a < 0x4000:
            return s.rom[a]
        if a < 0x8000:
            return s.rom[s.rombase + a]
        if a < 0xA000:
            return s.vram[a - 0x8000]
        if a < 0xC000:
            return 0xFF
        if a < 0xE000:
            return s.wram[a - 0xC000]
        if a < 0xFE00:
            return s.wram[a - 0xE000]
        if a < 0xFEA0:
            return s.oam[a - 0xFE00]
        if a < 0xFF00:
            return 0xFF
        if a < 0xFF80:
            return s.ior(a)
        return s.hram[a - 0xFF80]

    def wb(s, a, v):
        if a >= 0xFF80:
            s.hram[a - 0xFF80] = v
        elif a >= 0xFF00:
            s.iow(a, v)
        elif a >= 0xC000:
            if a < 0xE000:
                s.wram[a - 0xC000] = v
                if s.wlog is not None and s.wlo <= a <= s.whi:
                    s.wlog.append((s.frame, s.pc, s.rombank, a, v))
            elif a < 0xFE00:
                s.wram[a - 0xE000] = v
            elif a < 0xFEA0:
                s.oam[a - 0xFE00] = v
        elif a >= 0x8000:
            if a < 0xA000:
                s.vram[a - 0x8000] = v
                if s.vlog is not None:
                    s.vlog.append((s.frame, s.pc, s.rombank, a, v))
        elif a < 0x2000:
            pass
        elif a < 0x4000:
            s.lo5 = (v & 0x1F) or 1
            s._bank()
        elif a < 0x6000:
            s.hi2 = v & 3
            s._bank()

    def _bank(s):
        b = ((s.hi2 << 5) | s.lo5) % s.nb
        s.rombank = b
        s.rombase = b * 0x4000 - 0x4000

    def ior(s, a):
        i = a - 0xFF00
        if i == 0:
            sel = s.io[0] & 0x30
            v = 0x0F
            b = s.buttons
            if not sel & 0x10:
                v &= ~(b & 0x0F)
            if not sel & 0x20:
                v &= ~((b >> 4) & 0x0F)
            return 0xC0 | sel | (v & 0x0F)
        if i == 4:
            return s.div16 >> 8
        if i == 7:
            return s.io[7] | 0xF8
        if i == 0x0F:
            return s.io[0x0F] | 0xE0
        if i == 0x41:
            if not s.lcd_on:
                return 0x80 | (s.io[0x41] & 0x78)
            line = s.cyc // 456
            lx = s.cyc - line * 456
            m = 1 if line >= 144 else (2 if lx < 80 else 3 if lx < 252 else 0)
            return 0x80 | (s.io[0x41] & 0x78) | (4 if line == s.io[0x45] else 0) | m
        if i == 0x44:
            return (s.cyc // 456) if s.lcd_on else 0
        return s.io[i]

    def iow(s, a, v):
        i = a - 0xFF00
        if i == 0:
            s.io[0] = v & 0x30
        elif i == 4:
            s.div16 = 0
        elif i == 0x40:
            old = s.io[0x40]
            s.io[0x40] = v
            if (old ^ v) & 0x80:
                s.cyc = 0
                s.last_line = 0
                s.stage = 0
                s.next_ev = 80
                s.lcd_on = bool(v & 0x80)
        elif i == 0x41:
            s.io[0x41] = v & 0x78
        elif i == 0x44:
            pass
        elif i == 0x46:
            src = v << 8
            for k in range(0xA0):
                s.oam[k] = s.rb(src + k)
            s.io[0x46] = v
        else:
            s.io[i] = v

    # ---- timing ----
    def hw(s, t):
        s.div16 = (s.div16 + t) & 0xFFFF
        tac = s.io[7]
        if tac & 4:
            s.tacc += t
            p = PER[tac & 3]
            while s.tacc >= p:
                s.tacc -= p
                n = s.io[5] + 1
                if n > 0xFF:
                    s.io[5] = s.io[6]
                    s.io[0x0F] |= 4
                else:
                    s.io[5] = n
        if s.lcd_on:
            s.cyc += t
            if s.cyc >= s.next_ev:
                s.ppu_event()

    def ppu_event(s):
        if s.cyc >= 70224:
            s.cyc -= 70224
        cyc = s.cyc
        line = cyc // 456
        lx = cyc - line * 456
        io = s.io
        stat = io[0x41]
        if line != s.last_line:
            s.last_line = line
            s.stage = 0
            if line == 144:
                io[0x0F] |= 1
                s.frame += 1
                if stat & 0x10:
                    io[0x0F] |= 2
            elif line < 144 and stat & 0x20:
                io[0x0F] |= 2
            if line == io[0x45] and stat & 0x40:
                io[0x0F] |= 2
        if line < 144:
            if s.stage < 1 and lx >= 80:
                s.stage = 1
            if s.stage < 2 and lx >= 252:
                s.stage = 2
                if stat & 0x08:
                    io[0x0F] |= 2
            s.next_ev = line * 456 + (80 if s.stage < 1 else 252 if s.stage < 2 else 456)
        else:
            s.next_ev = (line + 1) * 456

    # ---- CPU ----
    def run(s, until_frame, max_instr=None):
        R = s.R
        rom = s.rom
        rb = s.rb
        wb = s.wb
        hw = s.hw
        io = s.io
        hram = s.hram
        hooks = s.hooks
        pc = s.pcreg
        sp = s.sp
        F = s.F
        ime = s.ime
        halted = s.halted
        ei = s.ei
        count = 0
        while s.frame < until_frame:
            if max_instr is not None:
                count += 1
                if count > max_instr:
                    break
            s.pc = pc
            if hooks and pc in hooks:
                s.pcreg = pc
                s.sp = sp
                s.F = F
                hooks[pc](s)
            pend = io[0x0F] & hram[0x7F] & 0x1F
            if pend:
                halted = False
                if ime:
                    ime = False
                    i = 0
                    while not (pend >> i) & 1:
                        i += 1
                    io[0x0F] &= ~(1 << i)
                    sp = (sp - 2) & 0xFFFF
                    wb((sp + 1) & 0xFFFF, pc >> 8)
                    wb(sp, pc & 0xFF)
                    pc = 0x40 + 8 * i
                    hw(20)
                    continue
            if halted:
                hw(4)
                continue
            if pc < 0x4000:
                o = pc
            elif pc < 0x8000:
                o = s.rombase + pc
            else:
                o = -1
            if o >= 0:
                op = rom[o]
                b1 = rom[o + 1]
                b2 = rom[o + 2]
            else:
                op = rb(pc)
                b1 = rb((pc + 1) & 0xFFFF)
                b2 = rb((pc + 2) & 0xFFFF)
            x = op >> 6
            y = (op >> 3) & 7
            z = op & 7
            if x == 1:
                if op == 0x76:
                    halted = True
                    t = 4
                else:
                    if z == 6:
                        v = rb((R[4] << 8) | R[5])
                        t = 8
                    else:
                        v = R[z]
                        t = 4
                    if y == 6:
                        wb((R[4] << 8) | R[5], v)
                        t = 8
                    else:
                        R[y] = v
                pc += 1
            elif x == 2:
                if z == 6:
                    v = rb((R[4] << 8) | R[5])
                    t = 8
                else:
                    v = R[z]
                    t = 4
                R[7], F = alu(y, R[7], v, F)
                pc += 1
            elif x == 0:
                if z == 0:
                    if y == 0:
                        pc += 1
                        t = 4
                    elif y == 1:
                        nn = b1 | (b2 << 8)
                        wb(nn, sp & 0xFF)
                        wb((nn + 1) & 0xFFFF, sp >> 8)
                        pc += 3
                        t = 20
                    elif y == 2:
                        pc += 2
                        t = 4
                    elif y == 3:
                        pc = (pc + 2 + (b1 - 256 if b1 & 0x80 else b1)) & 0xFFFF
                        t = 12
                    else:
                        if cc_ok(y & 3, F):
                            pc = (pc + 2 + (b1 - 256 if b1 & 0x80 else b1)) & 0xFFFF
                            t = 12
                        else:
                            pc += 2
                            t = 8
                elif z == 1:
                    rr = y >> 1
                    if not y & 1:
                        if rr == 3:
                            sp = b1 | (b2 << 8)
                        else:
                            h, l = PAIRS[rr]
                            R[h] = b2
                            R[l] = b1
                        pc += 3
                        t = 12
                    else:
                        hl = (R[4] << 8) | R[5]
                        if rr == 3:
                            v = sp
                        else:
                            h, l = PAIRS[rr]
                            v = (R[h] << 8) | R[l]
                        r = hl + v
                        F = (F & 0x80) | (0x20 if (hl & 0xFFF) + (v & 0xFFF) > 0xFFF else 0) | (0x10 if r > 0xFFFF else 0)
                        R[4] = (r >> 8) & 0xFF
                        R[5] = r & 0xFF
                        pc += 1
                        t = 8
                elif z == 2:
                    rr = y >> 1
                    if rr == 0:
                        a = (R[0] << 8) | R[1]
                    elif rr == 1:
                        a = (R[2] << 8) | R[3]
                    else:
                        a = (R[4] << 8) | R[5]
                        d = 1 if rr == 2 else -1
                        n = (a + d) & 0xFFFF
                        R[4] = n >> 8
                        R[5] = n & 0xFF
                    if y & 1:
                        R[7] = rb(a)
                    else:
                        wb(a, R[7])
                    pc += 1
                    t = 8
                elif z == 3:
                    rr = y >> 1
                    d = -1 if y & 1 else 1
                    if rr == 3:
                        sp = (sp + d) & 0xFFFF
                    else:
                        h, l = PAIRS[rr]
                        v = (((R[h] << 8) | R[l]) + d) & 0xFFFF
                        R[h] = v >> 8
                        R[l] = v & 0xFF
                    pc += 1
                    t = 8
                elif z == 4:
                    if y == 6:
                        a = (R[4] << 8) | R[5]
                        r = (rb(a) + 1) & 0xFF
                        wb(a, r)
                        t = 12
                    else:
                        r = (R[y] + 1) & 0xFF
                        R[y] = r
                        t = 4
                    F = (F & 0x10) | (0x80 if not r else 0) | (0x20 if (r & 15) == 0 else 0)
                    pc += 1
                elif z == 5:
                    if y == 6:
                        a = (R[4] << 8) | R[5]
                        r = (rb(a) - 1) & 0xFF
                        wb(a, r)
                        t = 12
                    else:
                        r = (R[y] - 1) & 0xFF
                        R[y] = r
                        t = 4
                    F = (F & 0x10) | 0x40 | (0x80 if not r else 0) | (0x20 if (r & 15) == 15 else 0)
                    pc += 1
                elif z == 6:
                    if y == 6:
                        wb((R[4] << 8) | R[5], b1)
                        t = 12
                    else:
                        R[y] = b1
                        t = 8
                    pc += 2
                else:
                    a = R[7]
                    if y == 0:
                        c = a >> 7
                        R[7] = ((a << 1) | c) & 0xFF
                        F = c << 4
                    elif y == 1:
                        c = a & 1
                        R[7] = (a >> 1) | (c << 7)
                        F = c << 4
                    elif y == 2:
                        c = (F >> 4) & 1
                        R[7] = ((a << 1) | c) & 0xFF
                        F = (a >> 7) << 4
                    elif y == 3:
                        c = (F >> 4) & 1
                        R[7] = (a >> 1) | (c << 7)
                        F = (a & 1) << 4
                    elif y == 4:
                        cy = F & 0x10
                        if not F & 0x40:
                            if cy or a > 0x99:
                                a += 0x60
                                cy = 0x10
                            if (F & 0x20) or (a & 15) > 9:
                                a += 6
                        else:
                            if cy:
                                a -= 0x60
                            if F & 0x20:
                                a -= 6
                        a &= 0xFF
                        R[7] = a
                        F = (0x80 if not a else 0) | (F & 0x40) | cy
                    elif y == 5:
                        R[7] = a ^ 0xFF
                        F |= 0x60
                    elif y == 6:
                        F = (F & 0x80) | 0x10
                    else:
                        F = (F & 0x80) | ((F & 0x10) ^ 0x10)
                    pc += 1
                    t = 4
            else:  # x == 3
                if z == 0:
                    if y < 4:
                        if cc_ok(y, F):
                            pc = rb(sp) | (rb((sp + 1) & 0xFFFF) << 8)
                            sp = (sp + 2) & 0xFFFF
                            t = 20
                        else:
                            pc += 1
                            t = 8
                    elif y == 4:
                        wb(0xFF00 | b1, R[7])
                        pc += 2
                        t = 12
                    elif y == 6:
                        R[7] = rb(0xFF00 | b1)
                        pc += 2
                        t = 12
                    else:
                        sg = b1 - 256 if b1 & 0x80 else b1
                        r = (sp + sg) & 0xFFFF
                        F = (0x20 if (sp & 15) + (b1 & 15) > 15 else 0) | (0x10 if (sp & 0xFF) + b1 > 0xFF else 0)
                        if y == 5:
                            sp = r
                            t = 16
                        else:
                            R[4] = r >> 8
                            R[5] = r & 0xFF
                            t = 12
                        pc += 2
                elif z == 1:
                    if not y & 1:
                        v = rb(sp) | (rb((sp + 1) & 0xFFFF) << 8)
                        sp = (sp + 2) & 0xFFFF
                        rr = y >> 1
                        if rr == 3:
                            R[7] = v >> 8
                            F = v & 0xF0
                        else:
                            h, l = PAIRS[rr]
                            R[h] = v >> 8
                            R[l] = v & 0xFF
                        pc += 1
                        t = 12
                    elif y == 1 or y == 3:
                        pc = rb(sp) | (rb((sp + 1) & 0xFFFF) << 8)
                        sp = (sp + 2) & 0xFFFF
                        if y == 3:
                            ime = True
                        t = 16
                    elif y == 5:
                        pc = (R[4] << 8) | R[5]
                        t = 4
                    else:
                        sp = (R[4] << 8) | R[5]
                        pc += 1
                        t = 8
                elif z == 2:
                    if y < 4:
                        if cc_ok(y, F):
                            pc = b1 | (b2 << 8)
                            t = 16
                        else:
                            pc += 3
                            t = 12
                    elif y == 4:
                        wb(0xFF00 | R[1], R[7])
                        pc += 1
                        t = 8
                    elif y == 6:
                        R[7] = rb(0xFF00 | R[1])
                        pc += 1
                        t = 8
                    elif y == 5:
                        wb(b1 | (b2 << 8), R[7])
                        pc += 3
                        t = 16
                    else:
                        R[7] = rb(b1 | (b2 << 8))
                        pc += 3
                        t = 16
                elif z == 3:
                    if y == 0:
                        pc = b1 | (b2 << 8)
                        t = 16
                    elif y == 1:
                        cop = b1
                        cx = cop >> 6
                        cy_ = (cop >> 3) & 7
                        cz = cop & 7
                        if cz == 6:
                            a = (R[4] << 8) | R[5]
                            v = rb(a)
                        else:
                            v = R[cz]
                        if cx == 0:
                            if cy_ == 0:
                                c = v >> 7
                                r = ((v << 1) | c) & 0xFF
                            elif cy_ == 1:
                                c = v & 1
                                r = (v >> 1) | (c << 7)
                            elif cy_ == 2:
                                c = v >> 7
                                r = ((v << 1) | ((F >> 4) & 1)) & 0xFF
                            elif cy_ == 3:
                                c = v & 1
                                r = (v >> 1) | (((F >> 4) & 1) << 7)
                            elif cy_ == 4:
                                c = v >> 7
                                r = (v << 1) & 0xFF
                            elif cy_ == 5:
                                c = v & 1
                                r = (v >> 1) | (v & 0x80)
                            elif cy_ == 6:
                                c = 0
                                r = ((v << 4) | (v >> 4)) & 0xFF
                            else:
                                c = v & 1
                                r = v >> 1
                            F = (0x80 if not r else 0) | (c << 4)
                        elif cx == 1:
                            F = (F & 0x10) | 0x20 | (0x80 if not (v >> cy_) & 1 else 0)
                            r = None
                        elif cx == 2:
                            r = v & ~(1 << cy_) & 0xFF
                        else:
                            r = v | (1 << cy_)
                        if cz == 6:
                            if r is not None:
                                wb(a, r)
                            t = 12 if cx == 1 else 16
                        else:
                            if r is not None:
                                R[cz] = r
                            t = 8
                        pc += 2
                    elif y == 6:
                        ime = False
                        ei = 0
                        pc += 1
                        t = 4
                    elif y == 7:
                        ei = 2
                        pc += 1
                        t = 4
                    else:
                        raise RuntimeError("illegal opcode %02x at %04x" % (op, pc))
                elif z == 4:
                    if y < 4:
                        if cc_ok(y, F):
                            ret = pc + 3
                            sp = (sp - 2) & 0xFFFF
                            wb((sp + 1) & 0xFFFF, ret >> 8)
                            wb(sp, ret & 0xFF)
                            pc = b1 | (b2 << 8)
                            t = 24
                        else:
                            pc += 3
                            t = 12
                    else:
                        raise RuntimeError("illegal opcode %02x at %04x" % (op, pc))
                elif z == 5:
                    if not y & 1:
                        rr = y >> 1
                        if rr == 3:
                            v = (R[7] << 8) | F
                        else:
                            h, l = PAIRS[rr]
                            v = (R[h] << 8) | R[l]
                        sp = (sp - 2) & 0xFFFF
                        wb((sp + 1) & 0xFFFF, v >> 8)
                        wb(sp, v & 0xFF)
                        pc += 1
                        t = 16
                    elif y == 1:
                        ret = pc + 3
                        sp = (sp - 2) & 0xFFFF
                        wb((sp + 1) & 0xFFFF, ret >> 8)
                        wb(sp, ret & 0xFF)
                        pc = b1 | (b2 << 8)
                        t = 24
                    else:
                        raise RuntimeError("illegal opcode %02x at %04x" % (op, pc))
                elif z == 6:
                    R[7], F = alu(y, R[7], b1, F)
                    pc += 2
                    t = 8
                else:
                    ret = pc + 1
                    sp = (sp - 2) & 0xFFFF
                    wb((sp + 1) & 0xFFFF, ret >> 8)
                    wb(sp, ret & 0xFF)
                    pc = y * 8
                    t = 16
            pc &= 0xFFFF
            hw(t)
            if ei:
                ei -= 1
                if ei == 0:
                    ime = True
        s.pcreg = pc
        s.sp = sp
        s.F = F
        s.ime = ime
        s.halted = halted
        s.ei = ei


if __name__ == "__main__":
    import sys, time
    rom = open(sys.argv[1], "rb").read()
    g = GB(rom)
    t0 = time.time()
    g.run(int(sys.argv[2]) if len(sys.argv) > 2 else 120)
    print("frames", g.frame, "pc %04x" % g.pcreg, "time %.1fs" % (time.time() - t0))
