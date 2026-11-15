"""Test build: print a pangram into message 0 of stream 0 to check the English font in game.
"""
from romtool import *
from script_io import *
from fonttool import *
def message(pages):
    """pages: list of lists of <=3 lines; builds bytes with correct terminators."""
    out=b''
    for pi,page in enumerate(pages):
        for li,s in enumerate(page):
            c=encode(s); assert len(c)<=12,(s,len(c))
            last_line=(li==len(page)-1); last_page=(pi==len(pages)-1)
            t=1 if not last_line else (0x0d if last_page else 0x0c)
            out+=bytes([0x80+len(c)])+c+bytes([t])
    assert len(out)<=128
    return out
if __name__=="__main__":
    streams=[load_stream(b,a)['msgs'] for b,a in stream_entries()]
    streams[0][0]=message([["The quick","brown fox","jumps over"],
                           ["the lazy","dog. Hello,","Ran! It's me"],
                           ["Case closed!","(Shinichi)","A/B & C-D;E:F"[:12]]])
    R,placed=build_rom(bytes(rom),streams)
    apply_font(R); fix_header(R)
    open('font_test.gb','wb').write(R); print("ok")
