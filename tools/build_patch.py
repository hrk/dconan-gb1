#!/usr/bin/env python3
"""Build the English ROM + IPS patch from translation/*.txt
usage: python3 build_patch.py [--speedhack] [translation_dir] [out_rom] [out_ips]
  --speedhack  also apply speedhack.py (faster text); default output names then get a _speedhack suffix
Untranslated messages (containing TODO) keep the original Japanese bytes (will look garbled with the new font)."""
import os, sys, glob, re
from romtool import *
from script_io import *
from fonttool import *
from translate_tool import *

def eng_enc(ch):
    return CODES[ch]

def ips_make(orig, new):
    out = bytearray(b'PATCH'); n = len(new); i = 0; last_end = 0
    o = bytes(orig) + bytes(max(0, n - len(orig)))
    while i < n:
        if o[i] == new[i]: i += 1; continue
        j = i
        while j < n:
            if o[j] != new[j]: j += 1; continue
            # allow small equal gaps to merge records
            k = j
            while k < n and k - j < 6 and o[k] == new[k]: k += 1
            if k < n and k - j < 6 and o[k] != new[k]: j = k
            else: break
        start = i
        if start == 0x454F46: start -= 1
        data = new[start:j]
        for p in range(0, len(data), 0xFFFF):
            ch = data[p:p + 0xFFFF]
            out += (start + p).to_bytes(3, 'big') + len(ch).to_bytes(2, 'big') + ch
        i = j
        last_end = start + len(data)
    # an IPS patcher only grows the file up to the last record; the new ROM ends in unused (zero) banks, so without this
    # the result would be ~322 KB instead of 512 KB (header says 512 KB, some emulators / flash carts complain)
    if len(new) > len(orig) and last_end < n:
        out += (n - 1).to_bytes(3, 'big') + (1).to_bytes(2, 'big') + new[n - 1:n]
    out += b'EOF'
    return bytes(out)

def main(tdir='translation', out_rom='conan_en.gb', out_ips='conan_en.ips', speedhack=False):
    orig = bytes(rom)
    streams = [load_stream(b, a)['msgs'] for b, a in stream_entries()]
    done = todo = 0; errors = []
    for path in sorted(glob.glob(os.path.join(tdir, 's*.txt'))):
        msgs = read_file(path)
        for (si, mi), lines in msgs.items():
            if any(l.startswith('TODO') for l in lines):
                todo += 1; continue
            if not any(not (l.startswith('{') and not re.match(r'\{[0-9A-F]{2}\}', l)) for l in lines):
                continue                      # control-only message: keep original
            try:
                m = parse_message(lines, eng_enc)
            except KeyError as ex:
                errors.append('S%02d.M%03d unsupported character %s' % (si, mi, ex)); continue
            except Exception as ex:
                errors.append('S%02d.M%03d %s' % (si, mi, ex)); continue
            probs = check_message(m, max(3, max_page_lines(streams[si][mi])))
            if probs: errors.append('S%02d.M%03d %s' % (si, mi, '; '.join(probs))); continue
            streams[si][mi] = m; done += 1
    total = sum(len(s) for s in streams)
    print('translated %d / %d messages (%d TODO in files)' % (done, total, todo))
    for e in errors: print('  ERROR', e)
    R, placed = build_rom(orig, streams)
    apply_font(R)
    import nondialogue
    nd = nondialogue.apply(R)
    import screens
    nd += screens.apply(R, os.environ.get('CONAN_CARD_FONT'), verbose=True)
    import maps
    nd += maps.apply(R, verbose=True)
    import cipher
    nd += cipher.apply(R, verbose=True)
    for e in nd: print('  ERROR non-dialogue:', e); errors.append(e)
    print('non-dialogue strings patched: %d' % len(nondialogue.PATCHES), '+ %d names' % len(nondialogue.NAMES))
    if speedhack:
        import speedhack as sh
        for e in sh.apply(R): print('  ERROR speedhack:', e); errors.append(e)
        print('speedhack applied (%d patches)' % len(sh.SPEED_PATCHES))
    fix_header(R)
    open(out_rom, 'wb').write(R)
    open(out_ips, 'wb').write(ips_make(orig, R))
    print('banks used', sorted(set(p[0] for p in placed)), '| stream bytes', sum(p[2] for p in placed),
          '| ROM %d bytes | IPS %d bytes' % (len(R), os.path.getsize(out_ips)))
    return done, total, errors

if __name__ == '__main__':
    a = sys.argv[1:]
    sp = '--speedhack' in a
    a = [x for x in a if x != '--speedhack']
    if sp:                                   # keep the plain build's files untouched
        a = a + [None] * (3 - len(a))
        a[1] = a[1] or 'conan_en_speedhack.gb'; a[2] = a[2] or 'conan_en_speedhack.ips'; a[0] = a[0] or 'translation'
    main(*a, speedhack=sp)
