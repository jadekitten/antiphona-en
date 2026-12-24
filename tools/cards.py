"""Chapter title cards (shown after each chapter starts): 512x160 GIM picture #1 in d_/d0012, d0216, d0301,
d0402, d0501, d0601, d0701, d0714. Redrawn in English: white->pale-cyan fill, dark red outline, soft shadow.
Writes build/dec/d_/*.p and build/files/d_/*.p (recompressed), and build/cards/*.png previews."""
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import gim
from lyrics import encode_into
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; OOCH=ROOT+'/tools/c/ooch.exe'
FONT='C:/Windows/Fonts/arialbd.ttf'
CARDS={
'd0012':('Movement 1','The Puppet in Search of a Heart|and the First Bell'),
'd0216':('Movement 2','A Brave Departure|and a Fateful Reunion'),
'd0301':('Movement 3',"A Witch's Romance|Isn't Built in a Century"),
'd0402':('Movement 4',"Let's Meet in a Dream|of Hope and Reunion"),
'd0501':('Movement 5',"An Angel's Love Letter|and Two Hearts"),
'd0601':('Movement 6',"Love's Snow Falls|on a Silent, Beautiful Land"),
'd0701':('Movement 7','As the Storm Gathers,|the Angel Returns Home'),
'd0714':('Finale','The Song Angel Takes Wing|into a Sky of Staves'),
}
FILL_TOP=np.array([255,255,255]); FILL_BOT=np.array([200,250,250])
OUTLINE=np.array([64,0,0]); SHADOW=np.array([74,16,15])
def render(l1,l2,W=512,H=160):
    S=4; L=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(L)
    def fit(t,size,maxw):
        while size>12:
            f=ImageFont.truetype(FONT,size*S)
            if d.textlength(t,font=f)<=maxw*S: return f
            size-=1
        return ImageFont.truetype(FONT,size*S)
    a,b=l2.split('|'); f=fit(max(a,b,key=len),22,420)
    lines=[(l1,fit(l1,26,420),30),(a,f,72),(b,f,98)]
    for t,f,cy in lines: d.text((W//2*S,cy*S),t,font=f,fill=255,anchor='mm')
    fillm=np.asarray(L.resize((W,H),Image.LANCZOS),np.float32)/255
    O=L.filter(ImageFilter.MaxFilter(2*S+1)).filter(ImageFilter.MaxFilter(S+1)).filter(ImageFilter.GaussianBlur(S*0.5))
    outm=np.asarray(O.resize((W,H),Image.LANCZOS),np.float32)/255
    sh=np.zeros_like(outm); sh[2:,2:]=outm[:-2,:-2]
    sh=np.asarray(Image.fromarray((sh*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)),np.float32)/255*0.7
    # gradient per text line: top white -> bottom cyan within each line band
    grad=np.zeros((H,3),np.float32)
    for t,f,cy in lines:
        hh=f.size/S
        for y in range(max(0,int(cy-hh)),min(H,int(cy+hh))):
            k=np.clip((y-(cy-hh*0.45))/(hh*0.9),0,1); grad[y]=FILL_TOP*(1-k)+FILL_BOT*k
    rgb=np.zeros((H,W,3),np.float32); a=np.zeros((H,W),np.float32)
    # layer: shadow, outline, fill
    for col,m in ((SHADOW,sh),(OUTLINE,outm)):
        rgb=rgb*(1-m[...,None])+col*m[...,None]*1.0; a=a+m*(1-a)
    rgb=rgb*(1-fillm[...,None])+grad[:,None,:]*fillm[...,None]; a=a+fillm*(1-a)
    # rgb above is premultiplied-ish over transparent; un-premultiply
    out=np.zeros((H,W,4),np.uint8)
    out[...,:3]=np.clip(np.where(a[...,None]>0,rgb/np.maximum(a[...,None],1e-6),0),0,255)
    out[...,3]=np.clip(a*255,0,255)
    return out
def main():
    os.makedirs(ROOT+'/build/cards',exist_ok=True)
    for name,(l1,l2) in CARDS.items():
        rel=f'd_/{name}.p'; src=f'{ROOT}/dec/{rel}'; cur=f'{ROOT}/build/dec/{rel}'
        orig=open(src,'rb').read(); x=bytearray(open(cur if os.path.exists(cur) else src,'rb').read())
        done=0; i=orig.find(b'MIG.00.1PSP')
        while i>=0:
            ims=gim.to_images(orig[i:])
            for k,(I,im) in enumerate(ims):
                if (im['w'],im['h'])!=(512,160): continue
                blocks,img=gim.parse(orig[i:]); pals=blocks.get(5,[])
                new=render(l1,l2)
                g2=encode_into(bytes(x[i:]),im,img(pals[min(k,len(pals)-1)]),new)
                x[i:i+len(g2)]=g2; done+=1
                chk=gim.to_images(bytes(x[i:]))[k][0].convert('RGBA')
                bg=Image.new('RGBA',chk.size,(235,190,140,255)); bg.alpha_composite(chk); bg.convert('RGB').save(f'{ROOT}/build/cards/{name}.png')
            i=orig.find(b'MIG.00.1PSP',i+16)
        assert done==1,(name,done)
        os.makedirs(os.path.dirname(cur),exist_ok=True); open(cur,'wb').write(x)
        raw=f'{ROOT}/raw/{rel}'; out=f'{ROOT}/build/files/{rel}'; os.makedirs(os.path.dirname(out),exist_ok=True)
        if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',cur,out,raw],check=True,capture_output=True)
        else: open(out,'wb').write(bytes(x))
        print('card',name,l1,'/',l2)
if __name__=='__main__': main()
