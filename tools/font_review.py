import sys, json, numpy as np
sys.path.insert(0,'H:/work/antiphona_tl/tools')
import font_ocr as F
from PIL import Image, ImageDraw, ImageFont
lab=json.load(open('H:/work/antiphona_tl/font_auto.json',encoding='utf-8'))
fix=json.load(open('H:/work/antiphona_tl/font_fix.json',encoding='utf-8')) if len(sys.argv)>3 else {}
lf=ImageFont.truetype('C:/Windows/Fonts/YuGothM.ttc',26); nf=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',11,index=0)
r0,r1=int(sys.argv[1]),int(sys.argv[2]); S=3; per=18
cells=list(range(r0*36,r1*36))
rows=(len(cells)+per-1)//per
W=per*(F.CW*S+6); H=rows*(F.CH*S+48)
I=Image.new('RGB',(W,H),(30,30,30)); D=ImageDraw.Draw(I)
for k,i in enumerate(cells):
    rr,cc=divmod(k,per); x=cc*(F.CW*S+6); y=rr*(F.CH*S+48)
    a=(F.cells[i]*255).astype(np.uint8); g=Image.fromarray(a).resize((F.CW*S,F.CH*S),Image.NEAREST)
    I.paste(Image.merge('RGB',(g,g,g)),(x,y))
    t=fix.get(str(i), lab.get(str(i),['',0])[0])
    D.text((x,y+F.CH*S+2),t,font=lf,fill=(255,220,80) if str(i) in fix else (120,255,120))
    D.text((x,y+F.CH*S+32),str(i),font=nf,fill=(160,160,160))
I.save(f'H:/work/antiphona_tl/img/review_{r0:02d}_{r1:02d}.png')
