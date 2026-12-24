"""Menu/UI word atlases in system.p (GIM at 0x140, pictures #1, #2, #6, #7): every Japanese label is redrawn in
English inside its original rectangle, keeping the label's own colours (fill gradient, outline, glow).
Boxes come from build/sysboxes.json (alpha components, dilated 1x7); merged boxes are split by column runs."""
import sys,os,json,re,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import gim
from lyrics import encode_into
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; OOCH=ROOT+'/tools/c/ooch.exe'
REL='system.p'; GOFF=0x140
ARIAL='C:/Windows/Fonts/arialbd.ttf'; NARROW='C:/Windows/Fonts/LiberationSansNarrow-Bold.ttf'
# (picture, box) -> English.  (picture, box, part) for split boxes: part = index of the column run.
EN={
1:{0:'Sort',1:'Attack',2:'Miabel',3:'Usable By',4:'All',5:'Ignatz',6:'Remove',7:'Support',8:'Felicia',9:'Next',
   10:'Heal',11:'Clara',12:'Details',13:'Attack',14:'Asalato',15:'Exit',16:'All',17:'Pachika',18:'Lasting Effect',
   19:'Support',20:'Sophia',21:'Special Effect',22:'Heal',23:'Marjoly',24:'Status',25:'Name',26:'Ruirui',27:'Special',
   28:'HP',29:'Eringyaa',30:'Equip',31:'Stats',32:'Nyanko',33:'Skills',34:'Status',35:'Muffmoff',37:'Race',38:'Level',
   39:'Abilities',40:'Uses',(42,0):'Target',43:'Habitat',44:'EXP',45:'Name'},
2:{0:'Melody Cards',1:'Sub Members',4:'Tactics',5:'Items',8:'Main Members',9:'Special',(12,1):'OK!',
   33:'EXP',34:'Gained',36:'Level',38:'Got',39:'Info',40:'Up',42:'Got',43:'Item',45:'Qty.',46:'Tactics',(47,3):'Delete'},
6:{0:'Shards Earned',1:'Shards Needed',2:'Celesta',3:'Charge',4:'Confirm',5:'Puppets',6:'Create',7:'Advice',
   8:'Observation Notes',9:'Save',10:'Load',11:'People & Puppets',12:'Clef',13:'Lento',14:'Animato',15:'Dal Segno',
   16:'Dal',17:'Segno',18:'Words',19:'Monsters',20:'Home',21:'Likes',22:'Dislikes',23:'Voice',24:'Music',
   (25,0):'Sound FX',(25,1):'Confirm',26:'Options',28:'Musical',29:'Sell',30:'Guild',31:'Buy'},
7:{0:'Training',1:'Forget',2:'Compose',3:'Talk',4:'Price',5:'Total',6:'Owned',7:'Active',8:'Reward',
   9:'Request Board',10:'Details',12:'Zoom Out',13:'Map',14:'Zoom In',15:'Hide',16:'Equip',17:'Stop'},
}
def runs(A,box):
    x0,y0,x1,y1=box; col=(A[y0:y1+1,x0:x1+1,3]>40).any(0); out=[];s=None
    for x,v in enumerate(list(col)+[False]):
        if v and s is None:s=x
        if not v and s is not None:
            sub=A[y0:y1+1,x0+s:x0+x,3]>40; ys=np.where(sub.any(1))[0]
            out.append((x0+s,y0+ys.min(),x0+x-1,y0+ys.max())); s=None
    return out
def style(P):
    """P: RGBA crop of the original label. Returns fill top/bottom, outline, glow colour (or None)."""
    a=P[...,3]; rgb=P[...,:3].astype(np.float32); L=rgb@[0.3,0.59,0.11]
    solid=a>230
    hi=solid&(L>=np.percentile(L[solid],70)); lo=solid&(L<=np.percentile(L[solid],25))
    ys=np.where(hi)[0]; mid=(ys.min()+ys.max())/2 if len(ys) else P.shape[0]/2
    top=np.median(rgb[hi&(np.arange(P.shape[0])[:,None]<=mid)],0) if (hi&(np.arange(P.shape[0])[:,None]<=mid)).any() else np.median(rgb[hi],0)
    bot=np.median(rgb[hi&(np.arange(P.shape[0])[:,None]>mid)],0) if (hi&(np.arange(P.shape[0])[:,None]>mid)).any() else top
    out=np.median(rgb[lo],0)
    semi=(a>20)&(a<200); glow=np.median(rgb[semi],0) if semi.sum()>0.25*(a>20).sum() else None
    return top,bot,out,glow
def render(W,H,text,st,force=None,align='c',face=NARROW):
    top,bot,out,glow=st; S=4; pad=2 if glow is not None else 1
    d=ImageDraw.Draw(Image.new('L',(1,1))); f=ImageFont.truetype(face,force*S) if force else None
    def fits(fp,sz):
        bb=d.textbbox((0,0),text,font=ImageFont.truetype(fp,sz*S)); return bb[2]-bb[0]<=(W-2*pad-2)*S and bb[3]-bb[1]<=(H-2*pad)*S
    top_sz=max(H-2*pad+2,7)
    for sz in ([] if f else range(top_sz,5,-1)):
        if sz>=H*0.62 and fits(ARIAL,sz): f=ImageFont.truetype(ARIAL,sz*S); break
        if fits(NARROW,sz): f=ImageFont.truetype(NARROW,sz*S); break
    if f is None: f=ImageFont.truetype(NARROW,6*S)
    M=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(M); d.text(({'l':(pad+1)*S,'r':(W-pad-1)*S}.get(align,W*S//2),H*S//2),text,font=f,fill=255,anchor=align+'m' if align in 'lr' else 'mm')
    fm=np.asarray(M.resize((W,H),Image.LANCZOS),np.float32)/255
    om=np.asarray(M.filter(ImageFilter.MaxFilter(2*S+1)).filter(ImageFilter.MaxFilter(S+1)).resize((W,H),Image.LANCZOS),np.float32)/255
    rows=np.linspace(0,1,H)[:,None,None]; fill=top*(1-rows)+bot*rows
    rgb=np.zeros((H,W,3),np.float32); a=np.zeros((H,W),np.float32)
    if glow is not None:
        gm=np.asarray(M.filter(ImageFilter.MaxFilter(4*S+1)).filter(ImageFilter.GaussianBlur(S*1.2)).resize((W,H),Image.LANCZOS),np.float32)/255*0.8
        rgb=glow*gm[...,None]; a=gm.copy()
    rgb=rgb*(1-om[...,None])+out*om[...,None]; a=om+a*(1-om)
    rgb=rgb*(1-fm[...,None])+fill*fm[...,None]; a=fm+a*(1-fm)
    o=np.zeros((H,W,4),np.uint8); o[...,:3]=np.clip(rgb/np.maximum(a[...,None],1e-6),0,255); o[...,3]=np.clip(a*255,0,255); return o
# Profile labels (Name, Race, Habitat, Hometown, Likes, Dislikes): one font size for all, left-aligned, so they
# start on one column and end well before the values instead of being centred and squeezed to fit each box.
LEFT={(1,25),(1,37),(1,43),(6,20),(6,21),(6,22)}
# Two-piece headers on the battle results screen: pull the halves together so they read as one phrase.
ALIGN={(2,33):'r',(2,34):'l',(2,38):'r',(2,39):'l',(2,42):'r',(2,43):'l'}
# Character and doll names sit in equal 80-wide slots (checked in-game with an oversized label), so they are drawn at
# one size in a slot wide enough for the longest name instead of being squeezed to the width of the Japanese.
NAMES={(1,i) for i in (2,5,8,11,14,17,20,23,26,29,32,35)}|{(6,i) for i in (12,13,14,15,16,17)}
NAME_BOX=72; NAME_SIZE=11
# 'Support' tabs: same slot as the 'Attack' tab above them, for the same reason.
SLOT={(1,7):(1,1),(1,19):(1,13)}
def left_size(B):
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    for sz in range(13,5,-1):
        f=ImageFont.truetype(NARROW,sz)
        if all(d.textbbox((0,0),EN[k][i],font=f)[2]<=(B[str(k)][i][2]-B[str(k)][i][0]+1)-6 and sz<=B[str(k)][i][3]-B[str(k)][i][1]-1 for k,i in LEFT): return sz
    return 6
def main():
    B=json.load(open(ROOT+'/build/sysboxes.json'))
    src=f'{ROOT}/dec/{REL}'; cur=f'{ROOT}/build/dec/{REL}'
    orig=open(src,'rb').read(); x=bytearray(open(cur if os.path.exists(cur) else src,'rb').read())
    nth=[m.start() for m in re.finditer(b'MIG.00.1PSP',orig)].index(GOFF)
    G=[m.start() for m in re.finditer(b'MIG.00.1PSP',x)][nth]
    ims=gim.to_images(bytes(x[G:])); blocks,img=gim.parse(bytes(x[G:])); pals=blocks.get(5,[])
    oims=gim.to_images(orig[GOFF:])
    os.makedirs(ROOT+'/build/uilabels',exist_ok=True); n=0
    lsize=left_size(B)
    for k,tab in EN.items():
        I,im=ims[k]; O=np.asarray(oims[k][0].convert('RGBA')); A=O.copy()
        for key,text in tab.items():
            i,part=(key if isinstance(key,tuple) else (key,None))
            box=B[str(k)][i]
            if part is not None: box=runs(O,box)[part]
            x0,y0,x1,y1=box; P=O[y0:y1+1,x0:x1+1]
            # Draw only inside the Japanese label's own box: the game's sprite rectangle ends there, so text
            # drawn into the empty atlas space around it is clipped on screen (v1.3 'Usable By', 'Dislikes').
            st=style(P)
            if (k,i)==(2,12): st=(np.array([240,110,40.]),np.array([240,110,40.]),np.array([255,255,255.]),None)
            if (k,i) in NAMES: x1=x0+NAME_BOX-1; A[y0:y1+1,x0:x1+1]=render(NAME_BOX,y1-y0+1,text,st,force=NAME_SIZE,align='l',face=ARIAL)
            elif (k,i) in SLOT:
                s0,_,s1,_=B[str(k)][SLOT[k,i][1]]; A[y0:y1+1,x0:x1+1]=0; A[y0:y1+1,s0:s1+1]=render(s1-s0+1,y1-y0+1,text,st)
            elif (k,i) in LEFT: A[y0:y1+1,x0:x1+1]=render(x1-x0+1,y1-y0+1,text,st,force=lsize,align='l')
            else: A[y0:y1+1,x0:x1+1]=render(x1-x0+1,y1-y0+1,text,st,align=ALIGN.get((k,i),'c'))
            n+=1
        g2=encode_into(bytes(x[G:]),im,img(pals[min(k,len(pals)-1)]),A)
        x[G:G+len(g2)]=g2
        chk=gim.to_images(bytes(x[G:]))[k][0].convert('RGBA'); bg=Image.new('RGBA',chk.size,(40,70,40,255)); bg.alpha_composite(chk)
        bg.convert('RGB').resize((512,512),Image.NEAREST).save(f'{ROOT}/build/uilabels/sys{k}.png')
    os.makedirs(os.path.dirname(cur),exist_ok=True); open(cur,'wb').write(x)
    raw=f'{ROOT}/raw/{REL}'; out=f'{ROOT}/build/files/{REL}'; os.makedirs(os.path.dirname(out),exist_ok=True)
    if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',cur,out,raw],check=True,capture_output=True)
    else: open(out,'wb').write(bytes(x))
    print('UI labels',n)
if __name__=='__main__': main()
