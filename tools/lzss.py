"""LZSS exactly as the game's decoder (ROM 0x1A63): ring buffer 2048 bytes at C800-CFFF,
pre-filled with 0x20, write pointer starts at 2030 (=2048-18). Flag byte LSB first, 1=literal.
Match: b0 = pos low 8, b1 = (pos high bits<<4) | (len-3); len 3..18; pos = absolute ring index (<2048)."""
N=2048; R0=2030; FILL=0x20; THR=3
def lzss_decode(src, start, outlen, fill=FILL, r0=R0, n=N):
    ring=bytearray([fill])*n; r=r0
    out=bytearray(); i=start; flags=0; left=0
    while len(out)<outlen:
        if left==0:
            flags=src[i]; i+=1; left=8
        bit=flags&1; flags>>=1; left-=1
        if bit:
            b=src[i]; i+=1
            out.append(b); ring[r]=b; r=(r+1)%n
        else:
            c=src[i]; b=src[i+1]; i+=2
            pos=c|((b>>4)<<8); ln=(b&0xF)+THR
            for k in range(ln):
                v=ring[(pos+k)%n]
                out.append(v); ring[r]=v; r=(r+1)%n
    return bytes(out[:outlen]), i
