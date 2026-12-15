"""OOCH (clsOOLZSS) decompressor for Antiphona no Seikahime."""
import struct
def decompress(d, mode='ring', ringstart=0xEF, ob=None, lb=None):
    assert d[:4]==b'OOCH'
    comp,size=struct.unpack_from('<II',d,8)
    if ob is None: ob,lb=struct.unpack_from('<II',d,0x24) if False else (8,8)
    data=d[0x800:0x800+comp]; pos=0; n=len(data)*8
    out=bytearray(); N=1<<ob; ring=bytearray(N); r=ringstart
    def rd(k):
        nonlocal pos
        v=0
        for _ in range(k):
            v=(v<<1)|((data[pos>>3]>>(7-(pos&7)))&1); pos+=1
        return v
    while len(out)<size:
        if rd(1)==0:
            c=rd(8); out.append(c); ring[r]=c; r=(r+1)&(N-1)
        else:
            o=rd(ob); l=rd(lb)
            for k in range(l):
                if mode=='ring':
                    c=ring[(o+k)&(N-1)]
                else:
                    c=out[len(out)-(o if mode=='rel0' else o+1)]
                out.append(c); ring[r]=c; r=(r+1)&(N-1)
    return bytes(out[:size])
