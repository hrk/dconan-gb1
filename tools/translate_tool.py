#!/usr/bin/env python3
"""Editable translation format <-> game message bytes.

File format (one file per stream, UTF-8):
    --- S00.M000 ---
    # JP | <original line>         (comment, ignored)
    {T:00,00}                       speaker/portrait tag (verbatim control)
    First line of text              plain text line (auto terminator)
    Second line
    {PAGE}                          page break (previous line ends with 0C)
    Third page line<08>             optional explicit terminator override <xx>
    {R:0F}{R:0B}  /  {C:xx}         raw control tokens, kept verbatim
Rules: next element is a line -> terminator 01 ; {PAGE} -> 0C ; end of message -> 0D.
Inline raw glyph/variable codes inside text: {07}.  Lines starting with '#' are ignored.
"""
import re, os, sys
from script_io import *

LINE_RE_TERM = re.compile(r'<([0-9A-Fa-f]{2})>$')

def default_term(next_kind):
    return {'PAGE': 0x0C, 'line': 0x01, 'END': 0x0D, 'ctl': 0x01}[next_kind]

# ---------- bytes -> template lines ----------
def to_template(m, jp=True):
    """returns list of template lines for message bytes m (text kept as JP chars)"""
    tk = tokenize(m)
    # first build element list with explicit page markers
    els = []
    for k in tk:
        if k[0] == 'line':
            els.append(('line', k[1], k[2]))
        elif k[0] == 'tag':
            els.append(('ctl', '{T:%02X,%02X}' % (k[1], k[2])))
        elif k[0] == 'c12':
            els.append(('ctl', '{C:%02X}' % k[1]))
        else:
            els.append(('ctl', '{R:%02X}' % k[1]))
    out = []
    n = len(els)
    for i, e in enumerate(els):
        if e[0] == 'ctl':
            out.append(e[1]); continue
        _, chars, term = e
        nxt = els[i + 1] if i + 1 < n else None
        # page break handling: a line ending 0C becomes line + {PAGE}
        if term == 0x0C:
            out.append(chars_to_str(chars)); out.append('{PAGE}'); continue
        if nxt is None: dflt = 0x0D
        elif nxt[0] == 'line': dflt = 0x01
        else: dflt = 0x01
        s = chars_to_str(chars)
        if term != dflt: s += '<%02X>' % term
        out.append(s)
    return out

# ---------- template lines -> bytes ----------
def encode_text(s, enc):
    """enc: function char->code ; supports {xx} inline codes"""
    out = bytearray(); i = 0
    while i < len(s):
        if s[i] == '{':
            j = s.index('}', i); out.append(int(s[i + 1:j], 16)); i = j + 1
        else:
            out.append(enc(s[i])); i += 1
    return bytes(out)

def parse_message(lines, enc):
    """template lines (comments/blank already removed) -> bytes. raises ValueError on problems"""
    els = []
    for ln in lines:
        if ln == '{PAGE}': els.append(('PAGE',)); continue
        mt = re.fullmatch(r'\{T:([0-9A-F]{2}),([0-9A-F]{2})\}', ln)
        if mt: els.append(('raw', bytes([0x10, int(mt.group(1), 16), int(mt.group(2), 16), 0x11]))); continue
        mc = re.fullmatch(r'\{C:([0-9A-F]{2})\}', ln)
        if mc: els.append(('raw', bytes([0x12, int(mc.group(1), 16)]))); continue
        mr = re.fullmatch(r'(\{R:[0-9A-F]{2}\})+', ln)
        if mr:
            for x in re.findall(r'\{R:([0-9A-F]{2})\}', ln): els.append(('raw', bytes([int(x, 16)])))
            continue
        term = None
        mm = LINE_RE_TERM.search(ln)
        if mm: term = int(mm.group(1), 16); ln = ln[:mm.start()]
        els.append(('line', encode_text(ln, enc), term))
    out = bytearray(); n = len(els)
    for i, e in enumerate(els):
        if e[0] == 'PAGE': continue
        if e[0] == 'raw': out += e[1]; continue
        _, chars, term = e
        if len(chars) > 0x7F: raise ValueError('line too long')
        nxt = els[i + 1] if i + 1 < n else None
        if term is None:
            if nxt is None: term = 0x0D
            elif nxt[0] == 'PAGE': term = 0x0C
            else: term = 0x01
        out.append(0x80 + len(chars)); out += chars; out.append(term)
    return bytes(out)

# ---------- file level ----------
HDR_RE = re.compile(r'^--- S(\d+)\.M(\d+) ---$')
def read_file(path):
    """returns dict (stream,msg)-> list of lines (comments removed)"""
    msgs = {}; cur = None
    for raw in open(path, encoding='utf-8').read().split('\n'):
        line = raw.rstrip('\r')
        h = HDR_RE.match(line)
        if h: cur = (int(h.group(1)), int(h.group(2))); msgs[cur] = []; continue
        if cur is None or line.startswith('#') or line.strip() == '': continue
        msgs[cur].append(line)
    return msgs

def jp_encoder(ch):
    return REV[ch] if ch in REV else (_ for _ in ()).throw(KeyError(ch))

def make_template_file(stream_idx, path, glossary_note=''):
    b, a = stream_entries()[stream_idx]
    s = load_stream(b, a)
    out = ['# STREAM %02d  (bank %d @%04X)  -- %d messages' % (stream_idx, b, a, len(s['msgs'])),
           '# Edit the plain lines under each "--- S..M... ---" header. Keep {T:..}/{R:..}/{C:..} lines.',
           '# Limits: <=12 glyphs/line (THINK titles after {R:01}: <=15), <=3 lines/page, <=128 bytes/message.  Charset: A-Za-z0-9 ! ? , . \' " : ; - ( ) / & + …', '']
    for j, m in enumerate(s['msgs']):
        out.append('--- S%02d.M%03d ---' % (stream_idx, j))
        jp_lines = to_template(m)
        for l in jp_lines:
            out.append('# JP | ' + l)
        for l in jp_lines:
            if l.startswith('{') and not re.match(r'\{[0-9A-F]{2}\}', l) or l == '{PAGE}':
                out.append(l)                       # controls / page markers kept in place
            else:
                suf = LINE_RE_TERM.search(l)
                out.append('TODO' + (suf.group(0) if suf else ''))
        out.append('')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))

# ---------- validation ----------
def validate(lines_bytes_pairs=None):
    pass

def max_page_lines(m):
    page=0; mx=0
    for k in tokenize(m):
        if k[0]=='line':
            page+=1
            if k[2] in (0x0C,0x0D): mx=max(mx,page); page=0
        elif k==('raw',0x0C): mx=max(mx,page); page=0      # standalone {R:0C} = page break too
    return max(mx,page)

def check_message(m, maxpage=3):
    """structural checks on encoded message; returns list of problems"""
    probs = []
    tk0 = tokenize(m)
    # THINK-screen titles ({R:01} + one line ended by <00>) are drawn above the dialogue box and hold 15 glyphs (the JP max)
    maxline = 15 if tk0 and tk0[0] == ('raw', 0x01) else 12
    if len(m) > 128: probs.append('message %d bytes > 128' % len(m))
    page = 0
    for k in tokenize(m):
        if k[0] == 'line':
            if len(k[1]) > maxline: probs.append('line of %d glyphs > %d' % (len(k[1]), maxline))
            page += 1
            if k[2] in (0x0C, 0x0D):
                if page > maxpage: probs.append('page with %d lines > %d' % (page, maxpage))
                page = 0
        elif k == ('raw', 0x0C):          # standalone {R:0C}: page break (wait for button, clear), tested in the emulator
            if page > maxpage: probs.append('page with %d lines > %d before {R:0C}' % (page, maxpage))
            page = 0
    if page > maxpage: probs.append('unterminated page with %d lines' % page)
    return probs

if __name__ == '__main__':
    # round-trip self-test: every message -> template -> bytes must be identical
    bad = 0; tot = 0
    for si, (b, a) in enumerate(stream_entries()):
        s = load_stream(b, a)
        for mi, m in enumerate(s['msgs']):
            tot += 1
            tl = to_template(m)
            try:
                m2 = parse_message(tl, jp_encoder)
            except Exception as ex:
                bad += 1; print('ERR', si, mi, ex, tl[:3]); continue
            if m2 != m:
                bad += 1
                if bad <= 5: print('MISMATCH S%02d.M%03d' % (si, mi), m.hex(' ')[:80], '|', m2.hex(' ')[:80], tl[:4])
    print('round-trip: %d messages, %d failures' % (tot, bad))
