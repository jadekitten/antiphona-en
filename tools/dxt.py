"""PSP GIM DXT5 decode (fmt 10). PSP block = [color idx u32][c0 u16][c1 u16][alpha idx 6B][a0][a1]."""
import numpy as np, struct
def c565(c): return np.array([((c>>11)&31)*255//31,((c>>5)&63)*255//63,(c&31)*255//31],np.int32)
def decode(raw,w,h):
    out=np.zeros((h,w,4),np.uint8); bw=w//4; o=0
    for by in range(h//4):
        for bx in range(bw):
            b=raw[o:o+16]; o+=16
            idx,c0,c1=struct.unpack_from('<IHH',b,0)
            ab=int.from_bytes(b[8:14],'little'); a0,a1=b[14],b[15]
            C0,C1=c565(c0),c565(c1)
            cols=[C0,C1,(2*C0+C1)//3,(C0+2*C1)//3]
            al=[a0,a1]+([((8-i)*a0+(i-1)*a1)//7 for i in range(2,8)] if a0>a1 else [((4-i)*a0+(i-1)*a1)//5 for i in range(2,6)]+[0,255])
            for p in range(16):
                y,x=divmod(p,4)
                out[by*4+y,bx*4+x,:3]=cols[(idx>>(2*p))&3]; out[by*4+y,bx*4+x,3]=al[(ab>>(3*p))&7]
    return out
def encode(rgba):
    """simple DXT5 encoder (PSP block order), bounding-box endpoints"""
    h,w,_=rgba.shape; out=bytearray()
    for by in range(h//4):
        for bx in range(w//4):
            blk=rgba[by*4:by*4+4,bx*4:bx*4+4].reshape(16,4).astype(np.int32)
            A=blk[:,3]; a0,a1=int(A.max()),int(A.min())
            if a0==a1:
                if a0<255: a0+=1
                else: a1-=1
            pal=[a0,a1]+[((7-i)*a0+i*a1)//7 for i in range(1,7)]
            ai=[int(np.argmin([abs(int(v)-p) for p in pal])) for v in A]
            m=A>8; C=blk[m,:3] if m.any() else blk[:,:3]
            lum=C@np.array([3,6,1]); hi=C[lum.argmax()]; lo=C[lum.argmin()]
            def to565(c): return ((int(c[0])*31+127)//255<<11)|((int(c[1])*63+127)//255<<5)|((int(c[2])*31+127)//255)
            c0,c1=to565(hi),to565(lo)
            if c0<c1: c0,c1=c1,c0
            if c0==c1:
                idx=0
            else:
                P0,P1=c565(c0),c565(c1); cols=np.array([P0,P1,(2*P0+P1)//3,(P0+2*P1)//3])
                d=((blk[:,None,:3]-cols[None])**2).sum(2); sel=d.argmin(1)
                idx=0
                for p in range(16): idx|=int(sel[p])<<(2*p)
            ab=0
            for p in range(16): ab|=ai[p]<<(3*p)
            out+=struct.pack('<IHH',idx,c0,c1)+ab.to_bytes(6,'little')+bytes([a0,a1])
    return bytes(out)
