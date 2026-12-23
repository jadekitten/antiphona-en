"""English save-data banners. The game keeps its save icons as plain PNGs inside pack files (not GIM):
Icon.p = normal save, IconC.p = cleared save (star and gold frame), IconM.p and inst.p = install data."""
import os,sys,io,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import pack
from imgtext import draw_over,SEG
from PIL import Image
ROOT='H:/work/antiphona_tl'; OOCH=ROOT+'/tools/c/ooch.exe'
PNG=b'\x89PNG\r\n\x1a\n'
INSTALL=dict(font=SEG,top=(170,20,30),bot=(140,10,20),rim=(255,255,255),rimpx=1.4,glow=0)
def banner(P):
    """index and picture of the 144x80 icon in a pack"""
    for i in range(P.k):
        d=P.entry(i)
        if d[:8]==PNG:
            im=Image.open(io.BytesIO(d)).convert('RGB')
            if im.size==(144,80): return i,im
def main():
    en=np.asarray(Image.open(f'{ROOT}/build/sys/ICON0.PNG').convert('RGB')).astype(np.int32)
    load=lambda rel,b='dec': pack.Pack(open(f'{ROOT}/{b}/{rel}','rb').read())
    base=np.asarray(banner(load('Icon.p'))[1]).astype(np.int32)
    for rel in ('Icon.p','IconC.p','IconM.p','inst.p'):
        cur=f'{ROOT}/build/dec/{rel}'; keep=rel=='inst.p' and os.path.exists(cur)   # imgtext.py already changed inst.p
        P=load(rel,'build/dec' if keep else 'dec'); i,jp=banner(load(rel))
        out=en.copy()
        if rel=='IconC.p': out=out+np.asarray(jp).astype(np.int32)-base       # carry the star and the frame over
        out=np.clip(out,0,255).astype(np.uint8)
        if rel in ('IconM.p','inst.p'):
            A=np.dstack([out,np.full(out.shape[:2],255,np.uint8)]); draw_over(A,'Install Data',(22,60,122,78),14,INSTALL); out=A[...,:3]
        b=io.BytesIO(); Image.fromarray(out).save(b,'PNG',optimize=True)
        y=P.rebuild({i:b.getvalue()}); os.makedirs(os.path.dirname(cur),exist_ok=True); open(cur,'wb').write(y)
        Image.fromarray(out).save(f'{ROOT}/build/img/{rel}_en.png')
        raw=f'{ROOT}/raw/{rel}'; dst=f'{ROOT}/build/files/{rel}'; os.makedirs(os.path.dirname(dst),exist_ok=True)
        if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',cur,dst,raw],check=True,capture_output=True)
        else: open(dst,'wb').write(y)
        print('save banner',rel,len(b.getvalue()),'bytes')
if __name__=='__main__': main()
