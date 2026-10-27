import sys
from poc_build import *
def longmsg(pages):
    m=b''
    for p in range(1,pages+1):
        for l in range(1,4):
            term=1 if l<3 else (0x0c if p<pages else 0x0d)
            m+=line("P%d LINE %d"%(p,l),term)
    return m
if __name__=="__main__":
    pages=int(sys.argv[1]); m=longmsg(pages)
    make('poc_long.gb',{0:m}); print(pages,"pages,",len(m),"bytes")
