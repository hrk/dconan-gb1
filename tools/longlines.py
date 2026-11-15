"""Lint: print translation lines longer than 12 glyphs (counting {xx} as one glyph) for chosen stream files.
"""
import sys,re
from translate_tool import read_file
from fonttool import CODES
import glob
for f in sorted(glob.glob('/mnt/user-data/outputs/translation/s3[4-6].txt')):
    for k,lines in read_file(f).items():
        for l in lines:
            t=re.sub(r'<[0-9A-F]{2}>$','',l)
            if t.startswith('{') and not re.match(r'\{[0-9A-F]{2}\}',t): continue
            n=len(re.sub(r'\{[0-9A-F]{2}\}','X',t))
            if n>12: print(k,n,repr(l))
