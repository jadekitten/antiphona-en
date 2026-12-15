import struct,sys,itertools
def bits_msb(b):
    for x in b:
        for i in range(7,-1,-1): yield (x>>i)&1
def bits_lsb(b):
    for x in b:
        for i in range(8): yield (x>>i)&1
def rd(g,n,msb=True):
    v=0
    for i in range(n):
        bit=next(g)
        if msb: v=(v<<1)|bit
        else: v|=bit<<i
    return v
def dec(data,out_size,ob,lb,order,litflag,offmode,minlen,valmsb):
    g=(bits_msb if order else bits_lsb)(data); out=bytearray()
    try:
        while len(out)<out_size:
            f=next(g)
            if f==litflag: out.append(rd(g,8,valmsb))
            else:
                if offmode==0: o=rd(g,ob,valmsb); l=rd(g,lb,valmsb)
                else: l=rd(g,lb,valmsb); o=rd(g,ob,valmsb)
                l+=minlen; start=len(out)-o-1
                if start<0: return None
                for k in range(l): out.append(out[start+k])
    except StopIteration: return ('short',out)
    return ('ok',out)
d=open(sys.argv[1],'rb').read()
comp,size=struct.unpack_from('<II',d,8)
data=d[0x800:0x800+comp]
for order,lit,om,ml,vm in itertools.product([1,0],[0,1],[0,1],[1,2,3],[1,0]):
    r=dec(data,size,8,8,order,lit,om,ml,vm)
    if r and r[0]=='ok':
        out=r[1]; txt=sum(1 for c in out if 32<=c<127 or c==0)/len(out)
        print(order,lit,om,ml,vm,len(out),round(txt,2),bytes(out[:48]))
