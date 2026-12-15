"""Redraw the opening storybook text (Open.p GIM, DXT5 pages 4 and 6) in English -> build/files/Open.p"""
import sys,os,struct,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import pack,gim,dxt
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; OOCH=ROOT+'/tools/c/ooch.exe'
PAGES={4:["Once upon a time, at the edge of the",
"castle town of the Marl Kingdom,",
"there was a little place called Orange Village.",
"There lived a girl with a wondrous power:",
"she could make friends",
"with puppets.",
"The girl's name was Cornet.",
"Cornet dreamed of meeting a wonderful prince",
"and falling in love.",
"One day, in the Mysterious Forest,",
"the Prince of Marl saved Cornet's life,",
"and she fell head over heels for him.",
"But because he had helped Cornet,",
"the prince was turned to stone",
"by the wicked witch Marjoly",
"and carried away."],
6:["To save the prince, Cornet",
"set off on a journey with her puppets.",
"Fun times, happy times, hard times,",
"and sad times, too.",
"She went through all sorts of things.",
"And at last she defeated the wicked witch Marjoly,",
"and her love for the prince came true.",
"Then, time went by......",
"Now we turn to the Kingdom of Antiphona.",
"In this beautiful land overflowing with music,",
"a new story is about to begin."]}
FONT='C:/Windows/Fonts/georgiab.ttf'
def render(lines):
    S=4; W,H=512*S,512*S
    f=ImageFont.truetype(FONT,19*S)
    fill=Image.new('L',(W,H),0); d=ImageDraw.Draw(fill)
    for k,t in enumerate(lines):
        ff=f; sz=19
        while d.textlength(t,font=ff)>420*S: sz-=0.5; ff=ImageFont.truetype(FONT,int(sz*S))
        d.text((W/2,(k*32+16)*S),t,font=ff,fill=255,anchor='mm')
    outline=fill.filter(ImageFilter.MaxFilter(5*S+1))   # ~2.5px dark-red rim
    glow=outline.filter(ImageFilter.GaussianBlur(3*S))
    def ds(im): return np.asarray(im.resize((512,512),Image.LANCZOS),np.float32)/255
    F,O,G=ds(fill),ds(outline),ds(glow)
    y=np.arange(512)%32/32.0   # vertical gradient: light cream top -> warm gold bottom
    top=np.array([255,250,225]); bot=np.array([240,200,120])
    fillc=top[None,:]*(1-y[:,None])+bot[None,:]*y[:,None]
    rim=np.array([60,4,6],np.float32)
    rgb=fillc[:,None,:]*F[...,None]+rim*(1-F[...,None])
    a=np.clip(np.maximum(O,G*0.85),0,1)
    out=np.zeros((512,512,4),np.uint8); out[...,:3]=np.clip(rgb,0,255); out[...,3]=(a*255).astype(np.uint8)
    out[out[...,3]==0,:3]=0
    return out
def main():
    rel='Open.p'; x=open(f'{ROOT}/dec/{rel}','rb').read(); P=pack.Pack(x); g=bytearray(P.entry(1))
    b,img=gim.parse(bytes(g))
    for k,lines in PAGES.items():
        im=img(b[4][k]); rgba=render(lines)
        Image.fromarray(rgba).save(f'{ROOT}/build/prologue_{k}.png')
        g[im['data']:im['data']+512*512]=dxt.encode(rgba)
    y=P.rebuild({1:bytes(g)})
    os.makedirs(f'{ROOT}/build/dec',exist_ok=True); open(f'{ROOT}/build/dec/{rel}','wb').write(y)
    raw=f'{ROOT}/raw/{rel}'; out=f'{ROOT}/build/files/{rel}'
    if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',f'{ROOT}/build/dec/{rel}',out,raw],check=True,capture_output=True)
    else: open(out,'wb').write(y)
    print('wrote',out,os.path.getsize(out))
if __name__=='__main__': main()
