"""Proportional English glyphs for the game's 14x21 cells. Baseline: ink bottom on row 16, cap height ~11px."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
CW,CH=14,21; BASE=17; SC=4
FONTFILE='C:/Windows/Fonts/LiberationSansNarrow-Bold.ttf'; SIZE=16.0
_f=None
def font():
    global _f
    if _f is None: _f=ImageFont.truetype(FONTFILE,int(SIZE*SC))
    return _f
def glyph(ch):
    """returns (cell alpha uint8 14x21, a, b, c)"""
    f=font()
    adv=f.getlength(ch)/SC
    if ch==' ': return np.zeros((CH,CW),np.uint8),0,1,max(2,round(adv)-1)
    W=CW*SC*2; I=Image.new('L',(W,CH*SC),0); d=ImageDraw.Draw(I)
    d.text((SC*4,BASE*SC),ch,font=f,fill=255,anchor='ls')
    I=I.resize((CW*2,CH),Image.LANCZOS); A=np.asarray(I,np.float32)
    A=np.clip(A*1.15,0,255)
    cols=np.where(A.max(0)>24)[0]
    if len(cols)==0: return np.zeros((CH,CW),np.uint8),0,1,round(adv)
    x0,x1=cols.min(),cols.max()+1; b=min(x1-x0,CW)
    cell=np.zeros((CH,CW),np.uint8); cell[:,:b]=A[:,x0:x0+b].astype(np.uint8)
    pen0=4  # pen position in the 2x-wide canvas
    a=int(round(x0-pen0)); c=int(round(adv))-a-b
    a=max(a,0); c=max(c,0)
    return cell,a,b,c
def measure(s):
    return sum(sum(glyph(ch)[1:]) for ch in s)
def preview(text,path):
    x=2; row=np.zeros((CH,len(text)*14+8),np.float32)
    for ch in text:
        cell,a,b,c=glyph(ch); x+=a; row[:,x:x+b]=np.maximum(row[:,x:x+b],cell[:,:b]); x+=b+c
    I=Image.fromarray(row[:,:x+2].astype(np.uint8)); bg=Image.new('RGB',I.size,(40,110,100)); bg.paste((255,255,255),mask=I)
    bg.resize((bg.width*3,bg.height*3),Image.NEAREST).save(path)
