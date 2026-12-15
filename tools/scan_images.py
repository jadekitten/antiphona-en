"""Decode every GIM inside the given .p files -> build/img/<file>/<entry>_<img>.png and a contact sheet."""
import sys,os,glob
sys.path.insert(0,os.path.dirname(__file__))
import pack,gim,dxt
from PIL import Image
ROOT='H:/work/antiphona_tl'
def gims(buf):
    i=0
    while True:
        i=buf.find(b'MIG.00.1PSP',i)
        if i<0: return
        yield i; i+=16
def decode_all(g):
    b,img=gim.parse(g); out=[]
    pal=None
    for k,o in enumerate(b.get(4,[])):
        im=img(o)
        try:
            if im['fmt'] in (8,9,10):
                if im['fmt']!=10: continue
                out.append(Image.fromarray(dxt.decode(g[im['data']:im['data']+im['w']*im['h']],im['w'],im['h'])))
            elif k==0: out.append(gim.to_image(g)[0])
        except Exception as e: pass
    return out
for rel in sys.argv[1:]:
    x=open(f'{ROOT}/dec/{rel}','rb').read(); D=f'{ROOT}/build/img/{rel}'; os.makedirs(D,exist_ok=True)
    thumbs=[]
    for off in gims(x):
        import struct
        try: g=x[off:]; 
        except: continue
        try: ims=[I for I,_ in gim.to_images(g)]
        except Exception as e: print('err',off,e); continue
        for k,I in enumerate(ims):
            bg=Image.new('RGBA',I.size,(60,60,90,255)); bg.alpha_composite(I.convert('RGBA')); bg=bg.convert('RGB')
            bg.save(f'{D}/{off:08x}_{k}.png'); t=bg.copy(); t.thumbnail((256,256)); thumbs.append(t)
    if thumbs:
        n=len(thumbs); cols=4; rows=-(-n//cols); S=Image.new('RGB',(cols*256,rows*256))
        for i,t in enumerate(thumbs): S.paste(t,((i%cols)*256,(i//cols)*256))
        S.save(f'{ROOT}/build/img/{rel.replace("/","_")}_sheet.png')
    print(rel,len(thumbs))
