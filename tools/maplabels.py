"""World-map label sheets in MAP/99/m_099.p (GIM at 0x88b10): #1 place names (2 columns x 11 rows of
128x16 cells, 19px pitch), #2 chapter headers (7 x 160x28 cells, 33px pitch, label + title), #3 final chapter.
Dark-red fill with a cream outline, each label centred in its original cell."""
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import gim
from lyrics import encode_into
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; OOCH=ROOT+'/tools/c/ooch.exe'
REL='MAP/99/m_099.p'; GOFF=0x88b10
FONTS=['C:/Windows/Fonts/arialbd.ttf','C:/Windows/Fonts/LiberationSansNarrow-Bold.ttf']
FILL=np.array([132,23,10]); EDGE=np.array([255,250,204])
PLACES=[["Humming Hill","Baroque Fields","Royal Capital Stradiva","Cembalo","Fermata","Madrigal","Pandeiro",
         "Legato Bridge","Angklung","Purinland Grand Cathedral","Samaland Grand Cathedral"],
        ["Sunlit Forest Tamtam","Andante Countryside","Conga Highlands","Mt. Saun Gau","Timbales Coast","Mirliton Ruins",
         "Linzabel Snowfield","Forest of Darkness, Fagott","Castle Gravis","Tamunland Grand Cathedral","Wintaland Grand Cathedral"]]
def chapters():
    from cards import CARDS
    return [(a,b.replace('|',' ')) for a,b in (CARDS[k] for k in sorted(CARDS))]
def draw(canvas,box,text,size):
    """box=(x0,y0,x1,y1) inclusive cell; text centred, shrunk/narrowed to fit."""
    x0,y0,x1,y1=box; W=x1-x0+1; H=y1-y0+1; S=4
    tries=[(FONTS[0],size),(FONTS[0],size-1)]+[(FONTS[1],z) for z in range(size+1,6,-1)]
    for fp,sz in tries:
        f=ImageFont.truetype(fp,sz*S); L=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(L)
        if d.textlength(text,font=f)<=(W-4)*S: break
    d.text((W*S//2,H*S//2),text,font=f,fill=255,anchor='mm')
    fm=np.asarray(L.resize((W,H),Image.LANCZOS),np.float32)/255
    om=np.asarray(L.filter(ImageFilter.MaxFilter(2*S+1)).resize((W,H),Image.LANCZOS),np.float32)/255
    a=np.maximum(fm,om); rgb=EDGE*(1-fm[...,None])+FILL*fm[...,None]
    blk=canvas[y0:y1+1,x0:x1+1]; blk[...,:3]=rgb.astype(np.uint8); blk[...,3]=(np.clip(a,0,1)*255).astype(np.uint8)
def main():
    src=f'{ROOT}/dec/{REL}'; cur=f'{ROOT}/build/dec/{REL}'
    orig=open(src,'rb').read(); x=bytearray(open(cur if os.path.exists(cur) else src,'rb').read())
    ims=gim.to_images(orig[GOFF:]); blocks,img=gim.parse(orig[GOFF:]); pals=blocks.get(5,[])
    import re
    nth=[m.start() for m in re.finditer(b'MIG.00.1PSP',orig)].index(GOFF)
    G=[m.start() for m in re.finditer(b'MIG.00.1PSP',x)][nth]   # same picture in the (possibly grown) build copy
    os.makedirs(ROOT+'/build/maplabels',exist_ok=True)
    ch=chapters()
    for k in (1,2,3):
        I,im=ims[k]; A=np.zeros((im['h'],im['w'],4),np.uint8)
        if k==1:
            for c,col in enumerate(PLACES):
                for r,t in enumerate(col): draw(A,(c*128,r*19,c*128+127,r*19+16),t,12)
        else:
            rows=ch[:7] if k==2 else ch[7:]
            for r,(l1,l2) in enumerate(rows):
                y=r*33+1; draw(A,(0,y,159,y+12),l1,11); draw(A,(0,y+13,159,y+27),l2,11)
        g2=encode_into(bytes(x[G:]),im,img(pals[min(k,len(pals)-1)]),A)
        x[G:G+len(g2)]=g2
        chk=gim.to_images(bytes(x[G:]))[k][0].convert('RGBA'); bg=Image.new('RGBA',chk.size,(60,90,60,255)); bg.alpha_composite(chk)
        bg.convert('RGB').resize((chk.size[0]*2,chk.size[1]*2),Image.NEAREST).save(f'{ROOT}/build/maplabels/m099_{k}.png')
    os.makedirs(os.path.dirname(cur),exist_ok=True); open(cur,'wb').write(x)
    raw=f'{ROOT}/raw/{REL}'; out=f'{ROOT}/build/files/{REL}'; os.makedirs(os.path.dirname(out),exist_ok=True)
    if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',cur,out,raw],check=True,capture_output=True)
    else: open(out,'wb').write(bytes(x))
    print('map labels: m_099 #1-#3')
if __name__=='__main__': main()
