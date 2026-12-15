"""Redraw the title logo (Title.p / TDemo.p shared picture 9535cdeb) in English.
Keeps the clock-tower emblem, wings and feather, clears the Japanese lettering, draws English text
in the original style (white->pink fill, maroon rim, cream halo; crimson subtitle with cream rim)."""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; S=4
TITLE1,TITLE2='Songstress of Antiphona',"The Angel's Score Op.A"
F='C:/Windows/Fonts/'
def mask_text(text,font,size,box,align='center'):
    f=ImageFont.truetype(F+font,size*S); x0,y0,x1,y1=box
    w=f.getlength(text)
    while w>(x1-x0)*S: size-=1; f=ImageFont.truetype(F+font,size*S); w=f.getlength(text)
    im=Image.new('L',(512*S,512*S),0); d=ImageDraw.Draw(im)
    x={'center':(x0+x1)/2*S-w/2,'right':x1*S-w,'left':x0*S}[align]
    d.text((x,(y0+y1)/2*S),text,font=f,fill=255,anchor='lm')
    return im
def grow(m,r): return m.filter(ImageFilter.MaxFilter(2*r*S+1)) if r else m
def down(m): return np.asarray(m.resize((512,512),Image.LANCZOS)).astype(np.float32)/255
def layer(col,a): return np.dstack([np.broadcast_to(np.array(col,np.float32).reshape((1,1,3)) if np.ndim(col)==1 else col,(512,512,3)),a])
def over(dst,src):
    a=src[...,3:4]; out=dst.copy()
    out[...,3:4]=a+dst[...,3:4]*(1-a)
    out[...,:3]=(src[...,:3]*a+dst[...,:3]*dst[...,3:4]*(1-a))/np.maximum(out[...,3:4],1e-6)
    return out
def build(orig):
    O=np.asarray(orig.convert('RGBA')).astype(np.float32)/255
    O=O.copy()
    # clear the Japanese lettering bands (feathered)
    import cv2
    I=(O*255).astype(np.int32); r,g,b,a=I[...,0],I[...,1],I[...,2],I[...,3]
    mar=((a>80)&(r>70)&(g<80)&(b<95)&(r-g>38)).astype(np.uint8)*255
    mar[:84]=0; mar[192:]=0
    m=cv2.morphologyEx(cv2.dilate(mar,np.ones((3,3),np.uint8)),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    ff=m.copy(); fm=np.zeros((514,514),np.uint8); cv2.floodFill(ff,fm,(0,0),255); m=m|cv2.bitwise_not(ff)
    hole=cv2.dilate(m,np.ones((5,5),np.uint8))
    pm=(O[...,:3]*O[...,3:4]*255).astype(np.uint8); al=(O[...,3]*255).astype(np.uint8)
    pm=cv2.inpaint(pm,hole,6,cv2.INPAINT_TELEA); al=cv2.inpaint(al,hole,6,cv2.INPAINT_TELEA)
    A=al.astype(np.float32)/255; O=np.dstack([pm.astype(np.float32)/255/np.maximum(A[...,None],1e-3),A]); O=np.clip(O,0,1)
    hm=cv2.GaussianBlur(hole.astype(np.float32)/255,(0,0),2)[...,None]
    O[...,:3]=O[...,:3]*(1-0.75*hm)+np.array([0.99,0.93,0.80])*0.75*hm
    t1=mask_text(TITLE1,'palab.ttf',40,(48,88,470,136))
    t2=mask_text(TITLE2,'palabi.ttf',27,(190,146,446,184),'right')
    m1=down(t1); m2=down(t2)
    # halo behind everything we draw
    halo=np.maximum(down(grow(t1,7).filter(ImageFilter.GaussianBlur(5*S))),down(grow(t2,6).filter(ImageFilter.GaussianBlur(4*S))))
    out=over(layer((0.99,0.93,0.79),np.clip(halo*1.6,0,0.97)),O)
    # title: maroon rim, white->pink gradient fill
    rim1=down(grow(t1,2)); yy=np.linspace(0,1,512)[:,None,None]
    g=np.clip((yy*512-96)/36,0,1)
    fill=np.dstack([np.ones((512,512)),1-0.27*g[...,0]*np.ones((1,512)),1-0.25*g[...,0]*np.ones((1,512))])
    out=over(out,layer((0.37,0.09,0.09),rim1))
    out=over(out,layer(fill,m1))
    # subtitle: cream rim, crimson fill
    rim2=down(grow(t2,2))
    out=over(out,layer((1.0,0.97,0.9),rim2))
    out=over(out,layer((0.72,0.11,0.24),m2))
    return Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8),'RGBA')
def original():
    """The Japanese logo picture (md5 9535cdeb) decoded from dec/Title.p; cached as build/img_Title_41c20_2.png."""
    p=f'{ROOT}/build/img_Title_41c20_2.png'
    if not os.path.exists(p):
        sys.path.insert(0,os.path.dirname(__file__)); import gim
        b=open(f'{ROOT}/dec/Title.p','rb').read(); gim.to_images(b[0x41c20:])[2][0].convert('RGBA').save(p)
    return Image.open(p)
if __name__=='__main__':
    o=original(); n=build(o); n.save(f'{ROOT}/build/logo_en.png')
    bg=Image.new('RGBA',(512,512),(40,90,140,255)); bg.alpha_composite(n)
    bg.crop((40,50,490,210)).resize((900,320)).save(sys.argv[1] if len(sys.argv)>1 else f'{ROOT}/build/logo_preview.png')
