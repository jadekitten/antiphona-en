import struct,sys,itertools
def dec(data,out_size,ob,lb,om,ml,ob_base):
    pos=0; n=len(data)*8; out=bytearray()
    def rd(k):
        nonlocal pos
        v=0
        for i in range(k):
            if pos>=n: raise EOFError
            v=(v<<1)|((data[pos>>3]>>(7-(pos&7)))&1); pos+=1
        return v
    try:
        while len(out)<out_size:
            if rd(1)==0: out.append(rd(8))
            else:
                if om==0: o=rd(ob); l=rd(lb)
                else: l=rd(lb); o=rd(ob)
                l+=ml; s=len(out)-o-ob_base
                if s<0: return None
                for k in range(l): out.append(out[s+k])
    except EOFError: return None
    return out,pos
files=sys.argv[1:]
for om,ml,base in itertools.product([0,1],[0,1,2,3],[0,1,2]):
    res=[]
    for f in files:
        d=open(f,'rb').read(); comp,size=struct.unpack_from('<II',d,8)
        r=dec(d[0x800:0x800+comp],size,8,8,om,ml,base)
        res.append(None if not r else (len(r[0])-size, comp*8-r[1]))
    if all(res): print(om,ml,base,res)
