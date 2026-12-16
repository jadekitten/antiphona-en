"""Read and write compressed PSP disc images (pure Python, standard library only).
  cso.py decompress IN.cso OUT.iso     (CSO v1/v2 and ZSO)
  cso.py compress   IN.iso OUT.cso     (CSO v1, deflate; what PSP custom firmware and PPSSPP read)
open_image(path) returns a seekable, readable file object of the uncompressed ISO, whatever the input is."""
import io,os,struct,sys,zlib

def lz4_block(src,size):
    """Decode one raw LZ4 block (as used by ZSO and CSO v2) to `size` bytes."""
    out=bytearray(); p=0; n=len(src)
    while p<n:
        tok=src[p]; p+=1; lit=tok>>4
        if lit==15:
            while True:
                b=src[p]; p+=1; lit+=b
                if b!=255: break
        out+=src[p:p+lit]; p+=lit
        if p>=n or len(out)>=size: break
        off=src[p]|src[p+1]<<8; p+=2; ml=tok&15
        if ml==15:
            while True:
                b=src[p]; p+=1; ml+=b
                if b!=255: break
        ml+=4; s=len(out)-off
        if off>=ml: out+=out[s:s+ml]
        else:
            for k in range(ml): out.append(out[s+k])
    return bytes(out[:size])

class CompressedImage(io.RawIOBase):
    """Random access to the uncompressed contents of a CSO/ZSO file."""
    def __init__(s,path):
        s.f=open(path,'rb'); h=s.f.read(24)
        magic,hsz,s.size,s.bs,s.ver,s.align=struct.unpack('<4sIQIBB',h[:22])
        if magic not in (b'CISO',b'ZISO'): raise ValueError('not a CSO/ZSO file: '+path)
        s.zso=magic==b'ZISO'; s.n=(s.size+s.bs-1)//s.bs
        s.f.seek(hsz if hsz>=24 else 24); s.idx=struct.unpack(f'<{s.n+1}I',s.f.read(4*(s.n+1)))
        s.pos=0; s.cache=(None,b'')
    def readable(s): return True
    def seekable(s): return True
    def seek(s,off,whence=0):
        s.pos=off if whence==0 else s.pos+off if whence==1 else s.size+off; return s.pos
    def tell(s): return s.pos
    def block(s,i):
        if s.cache[0]==i: return s.cache[1]
        a,b=s.idx[i],s.idx[i+1]; flag=a>>31
        start=(a&0x7fffffff)<<s.align; end=(b&0x7fffffff)<<s.align
        s.f.seek(start); raw=s.f.read(end-start); want=min(s.bs,s.size-i*s.bs)
        if s.ver>=2 and not s.zso:   # CSO v2: full-size block = stored, flag = LZ4, else deflate
            if len(raw)>=s.bs: d=raw[:want]
            elif flag: d=lz4_block(raw,want)
            else: d=zlib.decompressobj(-15).decompress(raw)[:want]
        elif flag: d=raw[:want]                                   # stored block
        elif s.zso: d=lz4_block(raw,want)
        else: d=zlib.decompressobj(-15).decompress(raw)[:want]
        assert len(d)==want,('bad block',i,len(d),want)
        s.cache=(i,d); return d
    def read(s,n=-1):
        if n is None or n<0: n=s.size-s.pos
        n=max(0,min(n,s.size-s.pos)); out=bytearray()
        while n:
            i,o=divmod(s.pos,s.bs); d=s.block(i)[o:o+n]
            out+=d; s.pos+=len(d); n-=len(d)
        return bytes(out)
    def close(s): s.f.close(); super().close()

def is_compressed(path):
    with open(path,'rb') as f: return f.read(4) in (b'CISO',b'ZISO')

def open_image(path):
    return CompressedImage(path) if is_compressed(path) else open(path,'rb')

def compress(isop,outp,bs=2048,level=9):
    size=os.path.getsize(isop); n=(size+bs-1)//bs
    align=0
    while (size+24+4*(n+1))>>align >= 1<<31: align+=1
    with open(isop,'rb') as f, open(outp,'wb') as o:
        o.write(struct.pack('<4sIQIBBH',b'CISO',24,size,bs,1,align,0))
        o.write(b'\0'*4*(n+1)); idx=[]; pos=24+4*(n+1)
        for i in range(n):
            pad=(-pos)%(1<<align); o.write(b'\0'*pad); pos+=pad
            d=f.read(bs); c=zlib.compressobj(level,zlib.DEFLATED,-15); z=c.compress(d)+c.flush()
            if len(z)>=len(d): idx.append((pos>>align)|0x80000000); z=d
            else: idx.append(pos>>align)
            o.write(z); pos+=len(z)
            if i%20000==0: print(f'\r  compressing {100*i//n}%',end='',flush=True)
        pad=(-pos)%(1<<align); o.write(b'\0'*pad); pos+=pad; idx.append(pos>>align)
        o.seek(24); o.write(struct.pack(f'<{n+1}I',*idx))
    print(f'\r  compressed {size} -> {os.path.getsize(outp)} bytes')

def decompress(inp,outp):
    with open_image(inp) as f, open(outp,'wb') as o:
        for b in iter(lambda:f.read(1<<22),b''): o.write(b)

if __name__=='__main__':
    c,a,b=sys.argv[1:4]
    if c=='compress': compress(a,b)
    elif c=='decompress': decompress(a,b)
    else: sys.exit(__doc__)
