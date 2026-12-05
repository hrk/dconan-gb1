#!/usr/bin/env python3
"""Optional text speed-up (build_patch.py --speedhack).

Origin: dcgb1_speedhack.ips (3rd-party).  It only changes 3 spots; the 4th/5th below are our own fix.
The game stores the TEXT SPEED setting in $C2BB as a per-character frame delay (copied to $C2C0 and counted
down by the text engine, bank 0 0x1C5F: delay 0 = one character per frame).
 original: HI=2 MID=3 LOW=4, default 3   (1 char every 3/4/5 frames)
 speedhack: HI=0 MID=1 LOW=2, default 1  (1 char every 1/2/3 frames)
 1. bank0 0x2B5F  default delay at game start        03 -> 01
 2. bank2 0xA62E  menu option -> delay table          02 03 04 -> 00 01 02
 3. bank0 0x3024/0x3028 (ours): CONFIG-menu cursor placement compares the stored delay with 2 and 3.
    The original hack leaves them, so with the new values the cursor would be drawn on the wrong option
    (0->LOW, 1->LOW, 2->HI).  We change them to compare with 0 and 1.
The header checksum byte the original IPS touches (0x14F) is recomputed by fix_header, so it is not copied.
"""
SPEED_PATCHES = [
    # (name, file offset, expected original bytes, new bytes)
    ('default text delay',          0x2B5F, '03',     '01'),
    ('option -> delay table',       0xA62E, '020304', '000102'),
    ('menu cursor: HI  (cp 2->0)',  0x3024, '02',     '00'),
    ('menu cursor: MID (cp 3->1)',  0x3028, '03',     '01'),
]

def apply(R):
    """Patch bytearray R in place; returns list of error strings (empty = ok)."""
    errs = []
    for name, off, old, new in SPEED_PATCHES:
        o, n = bytes.fromhex(old), bytes.fromhex(new)
        if bytes(R[off:off + len(o)]) != o:
            errs.append('speedhack %s @0x%X: expected %s found %s' % (name, off, old, bytes(R[off:off + len(o)]).hex()))
            continue
        R[off:off + len(n)] = n
    return errs
