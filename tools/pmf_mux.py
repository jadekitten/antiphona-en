"""Rebuild a PSMF (.pmf) with a new H.264 video ES, keeping the original header and audio packs.
usage: pmf_mux.py NAME  (raw/Mov/NAME.pmf + build/pmf/NAME_en.h264 -> build/media/Mov/NAME.pmf)"""
import sys,os,struct
ROOT='H:/work/antiphona_tl'; PK=2048
def rd_ts(b): return ((b[0]>>1)&7)<<30|(b[1]<<22)|((b[2]>>1)<<15)|(b[3]<<7)|(b[4]>>1)
def wr_ts(pre,t): return bytes([(pre<<4)|(((t>>30)&7)<<1)|1,(t>>22)&0xff,(((t>>15)&0x7f)<<1)|1,(t>>7)&0xff,((t&0x7f)<<1)|1])
def rd_scr(b): return ((b[0]>>3)&7)<<30|(b[0]&3)<<28|b[1]<<20|(b[2]>>3)<<15|(b[2]&3)<<13|b[3]<<5|b[4]>>3
def wr_scr(s): return bytes([0x40|(((s>>30)&7)<<3)|4|((s>>28)&3),(s>>20)&0xff,(((s>>15)&0x1f)<<3)|4|((s>>13)&3),(s>>5)&0xff,((s&0x1f)<<3)|4,1])
def main(name,srcp=None,esp=None,outp=None):
    srcp=srcp or f'{ROOT}/raw/Mov/{name}.pmf'; esp=esp or f'{ROOT}/build/pmf/{name}_en.h264'; outp=outp or f'{ROOT}/build/media/Mov/{name}.pmf'
    src=open(srcp,'rb').read(); hdr=bytearray(src[:PK]); d=src[PK:]
    packs=[d[i:i+PK] for i in range(0,len(d),PK)]
    tail=packs[0][4:14][6:]                       # mux rate + stuffing byte
    p0=packs[0]; o=14+(p0[13]&7); first_sys=b''
    while p0[o+3] in (0xbb,0xbf):
        ln=struct.unpack('>H',p0[o+4:o+6])[0]; first_sys+=p0[o:o+6+ln]; o+=6+ln
    vpes=p0[o:]; dts0=rd_ts(vpes[14:19]); pts0=rd_ts(vpes[9:14]); vscr0=rd_scr(p0[4:10])
    audio=[]
    for pk in packs:
        q=14+(pk[13]&7)
        while pk[q+3] in (0xbb,0xbf): q+=6+struct.unpack('>H',pk[q+4:q+6])[0]
        if pk[q+3]==0xbd: audio.append((rd_scr(pk[4:10]),pk))
    es=open(esp,'rb').read()
    # access units start at AUD NAL (00 00 00 01 09)
    starts=[]; i=es.find(b'\x00\x00\x00\x01\x09')
    while i>=0: starts.append(i); i=es.find(b'\x00\x00\x00\x01\x09',i+5)
    idr=set()
    for k,s in enumerate(starts):
        e=starts[k+1] if k+1<len(starts) else len(es); seg=es[s:e]; j=seg.find(b'\x00\x00\x01',5)
        while j>=0:
            if seg[j+3]&0x1f==5: idr.add(k); break
            if seg[j+3]&0x1f==1: break
            j=seg.find(b'\x00\x00\x01',j+3)
    nfr=len(starts); step=3003; delay=dts0-vscr0
    print(name,'frames',nfr,'idr',len(idr),'delay',delay/90000)
    vid=[]; pos=0; fi=0; first=True
    while pos<len(es):
        while fi+1<nfr and starts[fi+1]<=pos: fi+=1
        room=PK-14-(len(first_sys) if first else 0)-9
        # does an AU start inside this payload?
        nxt=fi if starts[fi]>=pos else fi+1
        def plan(h):
            return room-h
        hl=0; au=None
        if nxt<nfr and starts[nxt]<pos+plan(10):
            au=nxt; hl=13 if au in idr else 10
        pay=min(plan(hl),len(es)-pos)
        if au is not None and starts[au]>=pos+pay: au=None; hl=0; pay=min(plan(0),len(es)-pos)
        flags=0
        h=b''
        if au is not None:
            dts=dts0+au*step; h=wr_ts(3,dts+(pts0-dts0))+wr_ts(1,dts); flags=0xC0
            if au in idr: h+=b'\x1e\x60\xfb'; flags|=1
        body=es[pos:pos+pay]
        pes=b'\x00\x00\x01\xe0'+struct.pack('>H',3+len(h)+len(body))+bytes([0x81,flags,len(h)])+h+body
        pk=(first_sys if first else b'')+pes
        free=PK-14-len(pk)
        if free:
            if free<6: # stuff the PES header instead
                h2=h+b'\xff'*free; pes=b'\x00\x00\x01\xe0'+struct.pack('>H',3+len(h2)+len(body))+bytes([0x81,flags,len(h2)])+h2+body
                pk=(first_sys if first else b'')+pes
            else: pk+=b'\x00\x00\x01\xbe'+struct.pack('>H',free-6)+b'\xff'*(free-6)
        cur=au if au is not None else fi
        scr=dts0+cur*step-delay
        vid.append((scr,pk)); pos+=pay; first=False
    allp=sorted([(s,0,i,p) for i,(s,p) in enumerate(vid)]+[(s,1,i,p) for i,(s,p) in enumerate(audio)])
    # keep the first video pack (system header) first
    out=bytearray(); last=-10**9
    for s,kind,i,p in allp:
        s=max(s,last+40,0); last=s
        if kind==0: out+=b'\x00\x00\x01\xba'+wr_scr(s)+tail+p
        else: out+=b'\x00\x00\x01\xba'+wr_scr(s)+p[10:]
    assert len(out)%PK==0
    hdr[0x0C:0x10]=struct.pack('>I',len(out))
    os.makedirs(os.path.dirname(outp),exist_ok=True)
    open(outp,'wb').write(bytes(hdr)+bytes(out))
    print('video packs',len(vid),'audio packs',len(audio),'size',len(hdr)+len(out),'orig',len(src))
if __name__=='__main__': main(*sys.argv[1:])
