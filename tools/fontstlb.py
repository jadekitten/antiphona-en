"""FONTSTLB: 'FONTSTLB' u32 0, u16 a, u16 b, u32 n, u32 off[n] (relative to table start), strings of u32 (lo=ctl,hi=glyph) ending (1,0)."""
import struct
def parse(d,base=0):
    assert d[base:base+8]==b'FONTSTLB'
    _,a,b,n=struct.unpack_from('<IHHI',d,base+8)
    offs=struct.unpack_from(f'<{n}I',d,base+0x14)
    strs=[]
    for o in offs:
        p=base+o; ent=[]
        while True:
            v=struct.unpack_from('<I',d,p)[0]; p+=4
            ent.append((v&0xffff,v>>16))
            if v==1: break
        strs.append(ent)
    end=max(base+o for o in offs); 
    return dict(a=a,b=b,n=n,offs=offs,strs=strs)
def build(t,strs):
    n=len(strs); out=bytearray(b'FONTSTLB'+struct.pack('<IHHI',0,t['a'],t['b'],n)); out+=b'\0'*(4*n)
    for i,ent in enumerate(strs):
        struct.pack_into('<I',out,0x14+4*i,len(out))
        for lo,hi in ent: out+=struct.pack('<I',(hi<<16)|lo)
    return bytes(out)
