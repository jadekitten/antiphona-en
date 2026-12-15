"""Minimal GIM (MIG.00.1PSP) reader -> PIL Image. Supports RGBA5650/5551/4444/8888, idx4, idx8 with palette, swizzled or not."""
import struct
from PIL import Image
def _unswizzle(data,w_bytes,h):
    out=bytearray(len(data)); bw=w_bytes//16; i=0
    rows=(h+7)//8
    for by in range(rows):
        for bx in range(bw):
            for y in range(8):
                yy=by*8+y
                if yy>=h: i+=16; continue
                o=yy*w_bytes+bx*16
                out[o:o+16]=data[i:i+16]; i+=16
    return bytes(out)
def _decode_pixels(fmt,raw,w,h):
    if fmt==3:  # 8888
        return [struct.unpack_from('<4B',raw,i*4) for i in range(w*h)]
    px=[]
    if fmt in (0,1,2):
        for i in range(w*h):
            v=struct.unpack_from('<H',raw,i*2)[0]
            if fmt==0: px.append(((v&31)*255//31,((v>>5)&63)*255//63,((v>>11)&31)*255//31,255))
            elif fmt==1: px.append(((v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31,255 if v>>15 else 0))
            else: px.append(((v&15)*17,((v>>4)&15)*17,((v>>8)&15)*17,((v>>12)&15)*17))
        return px
    if fmt==4: return [ (raw[i//2]>>(4*(i&1)))&15 for i in range(w*h)]
    if fmt==5: return list(raw[:w*h])
    raise ValueError(f'fmt {fmt}')
def parse(buf):
    assert buf[:11]==b'MIG.00.1PSP'
    blocks={}; 
    def walk(off,end):
        while off+16<=min(end,len(buf)):
            bid,_,size,nxt,dat=struct.unpack_from('<HHIII',buf,off)
            blocks.setdefault(bid,[]).append(off)
            if bid in (2,3) and 0<dat<size: walk(off+dat,off+size)
            off+=size if size else end
    walk(0x10,len(buf))
    def img(off):
        bid,_,size,nxt,dat=struct.unpack_from('<HHIII',buf,off)
        h=off+dat
        hlen,_,fmt,order,w,hh,bpp,pbw,pbh=struct.unpack_from('<HHHHHHHHH',buf,h)
        poff=struct.unpack_from('<I',buf,h+0x1c)[0]
        return dict(fmt=fmt,order=order,w=w,h=hh,bpp=bpp,pbw=pbw,pbh=pbh,data=h+poff,end=off+size)
    return blocks,img
def to_image(buf):
    blocks,img=parse(buf)
    im=img(blocks[4][0]); pal=None
    if 5 in blocks:
        p=img(blocks[5][0]); praw=buf[p['data']:p['end']]
        pal=_decode_pixels(p['fmt'],praw,p['w'],1)
    w,h=im['w'],im['h']; bpp={0:16,1:16,2:16,3:32,4:4,5:8}[im['fmt']]
    stride_px=((w*bpp+127)//128)*128//bpp
    stride=stride_px*bpp//8; hh=((h+7)//8)*8
    raw=buf[im['data']:im['data']+stride*hh]
    if im['order']==1: raw=_unswizzle(raw,stride,hh)
    px=_decode_pixels(im['fmt'],raw,stride_px,h)
    if pal is not None: px=[pal[i] if i<len(pal) else (0,0,0,0) for i in px]
    I=Image.new('RGBA',(stride_px,h)); I.putdata([tuple(p) for p in px]); return I.crop((0,0,w,h)),im

def to_images(buf):
    """all pictures of a (multi-picture) GIM; picture k uses palette k (or the only palette)"""
    blocks,img=parse(buf); out=[]
    pals=blocks.get(5,[])
    for k,o in enumerate(blocks.get(4,[])):
        im=img(o)
        if im['fmt'] in (8,9,10):
            import dxt
            out.append((Image.fromarray(dxt.decode(buf[im['data']:im['data']+im['w']*im['h']],im['w'],im['h'])),im)); continue
        pal=None
        if pals:
            p=img(pals[min(k,len(pals)-1)]); pal=_decode_pixels(p['fmt'],buf[p['data']:p['end']],p['w'],1)
        w,h=im['w'],im['h']; bpp={0:16,1:16,2:16,3:32,4:4,5:8}[im['fmt']]
        stride_px=((w*bpp+127)//128)*128//bpp; stride=stride_px*bpp//8; hh=((h+7)//8)*8
        raw=buf[im['data']:im['data']+stride*hh]
        if im['order']==1: raw=_unswizzle(raw,stride,hh)
        px=_decode_pixels(im['fmt'],raw,stride_px,h)
        if pal is not None: px=[pal[i] if i<len(pal) else (0,0,0,0) for i in px]
        I=Image.new('RGBA',(stride_px,h)); I.putdata([tuple(q) for q in px]); out.append((I.crop((0,0,w,h)),im))
    return out
