"""Redraw small UI labels that are stored as images (title menu, game over, install)."""
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import gim
from lyrics import encode_into
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; OOCH=ROOT+'/tools/c/ooch.exe'
SEG='C:/Windows/Fonts/segoeuib.ttf'
TITLE=dict(font=SEG,top=(255,252,235),bot=(250,215,120),rim=(105,45,10),rimpx=1.6,glow=0)
GO=dict(font=SEG,top=(255,255,215),bot=(240,235,150),rim=(200,235,255),rimpx=1.2,glow=2.5,rima=0.35)
INST=dict(font=SEG,top=(255,255,255),bot=(235,225,225),rim=(110,40,40),rimpx=1.6,glow=0)
JOBS=[
 ('Title.p',0,0,[(0,0,128,24),(0,24,128,48),(0,48,128,72),(0,72,128,96),(128,0,256,24),(128,24,256,48),(128,48,256,72),(128,72,256,96),(0,144,128,168)],
  [("New Game",(4,0,124,24),15,TITLE),("Continue",(4,24,124,48),15,TITLE),("System",(4,48,124,72),15,TITLE),("Data Install",(4,72,124,96),15,TITLE),
   ("Music Hall",(132,0,252,24),15,TITLE),("Observation Notes",(132,24,252,48),15,TITLE),("Options",(132,48,252,72),15,TITLE),("BGM",(132,72,252,96),15,TITLE),
   ("Musicals",(4,144,124,168),15,TITLE)]),
 ('go.p',0,0,[(0,52,44,98),(44,52,88,98),(88,52,132,98),(132,52,176,98),(176,52,220,98),(0,98,44,142),(44,98,88,142)],
  [("Ga",(0,54,44,98),28,GO),("~",(44,54,88,98),28,GO),("me",(88,54,132,98),28,GO),("O",(132,54,176,98),28,GO),("~",(176,54,220,98),28,GO),
   ("ver",(0,98,44,142),28,GO),("~",(44,98,88,142),28,GO)]),
 ('inst.p',0,0,[(0,0,128,48),(0,49,128,93)],[("Installing!",(2,2,126,46),24,INST),("Done!",(2,50,126,92),24,INST)]),
]
def draw(base,text,box,size,st):
    S=4; x0,y0,x1,y1=box; W,H=x1-x0,y1-y0
    while True:
        f=ImageFont.truetype(st['font'],int(size*S)); L=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(L)
        if d.textlength(text,font=f)<=(W-4)*S or size<=8: break
        size-=0.5
    d.text((W*S/2,H*S/2),text,font=f,fill=255,anchor='mm')
    R=L.filter(ImageFilter.MaxFilter(int(st['rimpx']*2*S)|1))
    if st.get('glow'): R=Image.fromarray(np.maximum(np.asarray(R),np.asarray(L.filter(ImageFilter.MaxFilter(int(st['glow']*2*S)|1)).filter(ImageFilter.GaussianBlur(S*st['glow']/2)))))
    ds=lambda im: np.asarray(im.resize((W,H),Image.LANCZOS),np.float32)/255
    F,Rr=ds(L),ds(R)
    t=np.linspace(0,1,H)[:,None,None]; fill=np.array(st['top'])*(1-t)+np.array(st['bot'])*t
    rim=np.array(st['rim'],np.float32); ra=st.get('rima',1.0)
    a=np.clip(np.maximum(F,Rr*ra),0,1)
    rgb=(fill*F[...,None]+rim*(Rr*ra*(1-F))[...,None])/np.maximum(a,1e-6)[...,None]
    blk=base[y0:y1,x0:x1]; blk[...,:3]=np.clip(rgb,0,255).astype(np.uint8); blk[...,3]=(a*255).astype(np.uint8)
from version import VERSION as _V; VERSION='v'+_V
VER=dict(font=SEG,top=(255,250,235),bot=(245,225,190),rim=(70,35,20),rimpx=1.4,glow=0)
VERBOX=(436,254,478,270)     # lower-right of the title background (screen is 480x272)
def by_hash():
    """Pictures replaced wholesale, found by md5 of the decoded original."""
    import hashlib
    logo=np.array(Image.open(f'{ROOT}/build/logo_en.png').convert('RGBA'))
    def ver(A): A=A.copy(); draw_over(A,VERSION,VERBOX,11,VER); return A
    return {'9535cdeb':lambda A:logo,'c6c4b4f9':ver}
def draw_over(A,text,box,size,st):
    x0,y0,x1,y1=box; tmp=np.zeros((y1-y0,x1-x0,4),np.uint8); T=np.zeros_like(A); T[y0:y1,x0:x1]=0
    sub=A[y0:y1,x0:x1].copy(); B=np.zeros_like(A); draw(B,text,box,size,st)
    t=B[y0:y1,x0:x1].astype(np.float32); a=t[...,3:]/255
    sub=sub.astype(np.float32); sub[...,:3]=sub[...,:3]*(1-a)+t[...,:3]*a; sub[...,3:]=np.maximum(sub[...,3:],t[...,3:])
    A[y0:y1,x0:x1]=sub.astype(np.uint8)
def patch_hashes():
    import hashlib
    H=by_hash()
    for rel in ('Title.p','TDemo.p'):
        src=f'{ROOT}/dec/{rel}'; cur=f'{ROOT}/build/dec/{rel}'
        orig=open(src,'rb').read(); x=bytearray(open(cur if os.path.exists(cur) else src,'rb').read()); hit=0
        i=orig.find(b'MIG.00.1PSP')
        while i>=0:
            try: ims=gim.to_images(orig[i:])
            except Exception: ims=[]
            for k,(I,im) in enumerate(ims):
                h=hashlib.md5(np.asarray(I).tobytes()).hexdigest()[:8]
                if h in H:
                    A=H[h](np.array(I.convert('RGBA')))
                    blocks,img=gim.parse(orig[i:]); pals=blocks.get(5,[]); palimg=img(pals[min(k,len(pals)-1)]) if pals else None
                    g2=encode_into(bytes(x[i:]),im,palimg,A); x[i:i+len(g2)]=g2; hit+=1
                    Image.fromarray(A).save(f'{ROOT}/build/img/{rel}_{h}_en.png')
            i=orig.find(b'MIG.00.1PSP',i+16)
        os.makedirs(os.path.dirname(cur),exist_ok=True); open(cur,'wb').write(x)
        raw=f'{ROOT}/raw/{rel}'; out=f'{ROOT}/build/files/{rel}'; os.makedirs(os.path.dirname(out),exist_ok=True)
        if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',cur,out,raw],check=True,capture_output=True)
        else: open(out,'wb').write(bytes(x))
        print('patched',rel,hit,'pictures')
def main():
    for rel,gimno,k,clears,draws in JOBS:
        src=f'{ROOT}/dec/{rel}'; cur=f'{ROOT}/build/dec/{rel}'
        orig=open(src,'rb').read(); x=bytearray(open(cur if os.path.exists(cur) else src,'rb').read())
        offs=[]; i=orig.find(b'MIG.00.1PSP')
        while i>=0: offs.append(i); i=orig.find(b'MIG.00.1PSP',i+16)
        if rel=='Title.p': i=offs[-1]
        else: i=offs[gimno]
        I,im=gim.to_images(orig[i:])[k]; A=np.array(I.convert('RGBA'))
        for c in clears: A[c[1]:c[3],c[0]:c[2]]=0
        for t,box,sz,st in draws: draw(A,t,box,sz,st)
        blocks,img=gim.parse(orig[i:]); pals=blocks.get(5,[]); palimg=img(pals[min(k,len(pals)-1)])
        g2=encode_into(bytes(x[i:]),im,palimg,A); x[i:i+len(g2)]=g2
        bg=Image.new('RGBA',I.size,(60,60,90,255)); bg.alpha_composite(Image.fromarray(A)); bg.convert('RGB').save(f'{ROOT}/build/img/{rel}_en.png')
        os.makedirs(os.path.dirname(cur),exist_ok=True); open(cur,'wb').write(x)
        raw=f'{ROOT}/raw/{rel}'; out=f'{ROOT}/build/files/{rel}'; os.makedirs(os.path.dirname(out),exist_ok=True)
        if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',cur,out,raw],check=True,capture_output=True)
        else: open(out,'wb').write(bytes(x))
        print('patched',rel)
if __name__=='__main__': main(); patch_hashes()
