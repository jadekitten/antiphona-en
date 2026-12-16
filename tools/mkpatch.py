"""Create / apply a standard VCDIFF (RFC 3284) patch, compatible with xdelta3 and Delta Patcher.
  mkpatch.py make  ORIGINAL.iso PATCHED.iso OUT.xdelta
  mkpatch.py apply ORIGINAL.iso PATCH.xdelta OUT.iso
ORIGINAL may also be a compressed image (.cso or .zso). If OUT ends in .cso, the result is written as CSO
(see cso.py); otherwise as a plain ISO.
No secondary compression, default code table. Each target window is matched against the source
bytes at the same position (COPY), runs of one byte value (RUN) and literal data (ADD)."""
import sys,os,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cso
WIN=1<<23          # 8 MiB target windows
G=64               # match granularity
def varint(n):
    out=[n&0x7f]; n>>=7
    while n: out.append(0x80|(n&0x7f)); n>>=7
    return bytes(reversed(out))
def rdvar(b,p):
    n=0
    while True:
        c=b[p]; p+=1; n=(n<<7)|(c&0x7f)
        if not c&0x80: return n,p
def encode_window(tgt,src):
    data=bytearray(); inst=bytearray(); addr=bytearray()
    n=len(tgt); i=0; segs=[]          # (kind,start,end)
    while i<n:
        j=min(i+G,n); t=tgt[i:j]
        if j<=len(src) and src[i:j]==t: k='C'
        elif t.count(t[0])==len(t): k=('R',t[0])
        else: k='A'
        if segs and segs[-1][0]==k: segs[-1][2]=j
        else: segs.append([k,i,j])
        i=j
    # tiny copies/runs are cheaper as literals
    merged=[]
    for k,a,b in segs:
        if k!='A' and b-a<16: k='A'
        if merged and merged[-1][0]=='A' and k=='A': merged[-1][2]=b
        else: merged.append([k,a,b])
    for k,a,b in merged:
        if k=='C': inst+=bytes([19])+varint(b-a); addr+=varint(a)
        elif k=='A': inst+=bytes([1])+varint(b-a); data+=tgt[a:b]
        else: inst+=bytes([0])+varint(b-a); data.append(k[1])
    body=varint(n)+b'\0'+varint(len(data))+varint(len(inst))+varint(len(addr))+bytes(data)+bytes(inst)+bytes(addr)
    if src: return b'\x01'+varint(len(src))+varint(SRCPOS[0])+varint(len(body))+body
    return b'\x00'+varint(len(body))+body
SRCPOS=[0]
def make(srcp,dstp,outp):
    s=open(srcp,'rb'); d=open(dstp,'rb'); o=open(outp,'wb'); ssz=os.path.getsize(srcp)
    o.write(b'\xd6\xc3\xc4\x00\x00'); pos=0
    while True:
        t=d.read(WIN)
        if not t: break
        SRCPOS[0]=pos; s.seek(pos); src=s.read(min(len(t),max(0,ssz-pos))) if pos<ssz else b''
        o.write(encode_window(t,src)); pos+=len(t)
    o.close(); print('patch',outp,os.path.getsize(outp),'bytes')
def apply(srcp,patchp,outp):
    if outp.lower().endswith('.cso'):
        tmp=outp+'.tmp.iso'
        try: apply(srcp,patchp,tmp); cso.compress(tmp,outp)
        finally:
            if os.path.exists(tmp): os.remove(tmp)
        return
    s=cso.open_image(srcp); p=open(patchp,'rb').read(); o=open(outp,'wb')
    assert p[:4]==b'\xd6\xc3\xc4\x00' and p[4]==0,'unsupported header'
    q=5
    while q<len(p):
        wi=p[q]; q+=1; src=b''
        if wi&1:
            ssz,q=rdvar(p,q); spos,q=rdvar(p,q); s.seek(spos); src=s.read(ssz)
        dl,q=rdvar(p,q); end=q+dl
        tl,q=rdvar(p,q); assert p[q]==0; q+=1
        ld,q=rdvar(p,q); li,q=rdvar(p,q); la,q=rdvar(p,q)
        D=p[q:q+ld]; I=p[q+ld:q+ld+li]; A=p[q+ld+li:q+ld+li+la]; assert q+ld+li+la==end
        t=bytearray(); dp=ip=ap=0
        while ip<len(I):
            op=I[ip]; ip+=1; sz,ip=rdvar(I,ip)
            if op==1: t+=D[dp:dp+sz]; dp+=sz
            elif op==0: t+=bytes([D[dp]])*sz; dp+=1
            elif op==19:
                a,ap=rdvar(A,ap)
                if a+sz<=len(src): t+=src[a:a+sz]
                else:
                    for k in range(sz): t.append(src[a+k] if a+k<len(src) else t[a+k-len(src)])
            else: raise ValueError(op)
        assert len(t)==tl; o.write(t); q=end
    o.close()
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<22),b''): h.update(b)
    return h.hexdigest()
if __name__=='__main__':
    c=sys.argv[1]
    if c=='make': make(*sys.argv[2:5])
    elif c=='apply': apply(*sys.argv[2:5])
