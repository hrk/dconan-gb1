N=4096; THR=3
def lzss_decode(src, start, outlen, fill=0x00, r0=4078, maxin=None):
    ring=bytearray([fill])*N; r=r0
    out=bytearray(); i=start; flags=0; left=0
    while len(out)<outlen:
        if left==0:
            flags=src[i]; i+=1; left=8
        bit=flags&1; flags>>=1; left-=1
        if bit:
            b=src[i]; i+=1
            out.append(b); ring[r]=b; r=(r+1)%N
        else:
            c=src[i]; b=src[i+1]; i+=2
            pos=c|((b>>4)<<8); ln=(b&0xF)+THR
            for k in range(ln):
                v=ring[(pos+k)%N]
                out.append(v); ring[r]=v; r=(r+1)%N
    return bytes(out[:outlen]), i
