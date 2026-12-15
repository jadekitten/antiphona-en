import sys,json,numpy as np
sys.path.insert(0,'H:/work/antiphona_tl/tools')
import sheets as S
from PIL import Image,ImageDraw,ImageFont
ROOT='H:/work/antiphona_tl'
q=json.load(open(ROOT+'/review_queue.json',encoding='utf-8'))
fx=json.load(open(ROOT+'/queue_fix.json',encoding='utf-8')) if __import__('os').path.exists(ROOT+'/queue_fix.json') else {}
sheets={f'{p}@{o:x}':A for p,o,A in S.all_sheets()}
a,b=int(sys.argv[1]),int(sys.argv[2]); items=q[a:b]
lf=ImageFont.truetype('C:/Windows/Fonts/YuGothM.ttc',26); nf=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',11,index=0)
per=18; Sx=3; rows=(len(items)+per-1)//per
I=Image.new('RGB',(per*48,rows*111),(30,30,30)); D=ImageDraw.Draw(I)
for n,(name,k,ch,sc,nc) in enumerate(items):
    r,c=divmod(n,per); x=c*48; y=r*111
    g=Image.fromarray(S.cells(sheets[name])[k]).resize((42,63),Image.NEAREST); I.paste(Image.merge('RGB',(g,g,g)),(x,y))
    lab=fx.get(str(a+n),ch)
    D.text((x,y+65),lab,font=lf,fill=(255,220,80) if str(a+n) in fx else ((120,255,120) if sc>=0.6 else (255,120,120)))
    D.text((x,y+97),str(a+n),font=nf,fill=(160,160,160))
I.save(f'{ROOT}/img/q_{a:04d}.png')
