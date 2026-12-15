"""Replace burned-in JP lyric captions in a PMF movie with English and re-encode the video ES.
usage: pmf_sub.py NAME  (needs tl/NAME_caps.json + build/pmf/NAME_alpha.npy from pmf_caps.py)
-> build/pmf/NAME_en.h264 ; then pmf_mux.py builds the PMF."""
import sys,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; Y0,H,W=248,24,480; S=4
def render(text):
    for fn,sz in (('LiberationSans-Bold.ttf',15),('LiberationSansNarrow-Bold.ttf',16),('LiberationSansNarrow-Bold.ttf',15),('LiberationSansNarrow-Bold.ttf',14),('LiberationSansNarrow-Bold.ttf',13)):
        f=ImageFont.truetype('C:/Windows/Fonts/'+fn,sz*S); w=f.getlength(text)/S
        if w<=468: break
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    d.text((W*S/2,(H/2+0.5)*S),text,font=f,fill=255,anchor='mm')
    a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    o=np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(np.float32)/255
    return a,o
def main(name):
    C=json.load(open(f'{ROOT}/tl/video/{name}_caps.json',encoding='utf-8'))
    A=np.load(f'{ROOT}/build/pmf/{name}_alpha.npy'); n=len(A)
    for k,c in enumerate(C):
        if not c.get('en'): A[:,k]=0; continue
        lo=max(0,c['runs'][0][0]-45); hi=min(n,c['runs'][-1][1]+46)
        A[:lo,k]=0; A[hi:,k]=0
    R={k:render(c['en']) for k,c in enumerate(C) if c.get('en')}
    dec=subprocess.Popen(['ffmpeg','-v','quiet','-i',f'{ROOT}/raw/Mov/{name}.pmf','-map','0:v','-pix_fmt','rgb24','-f','rawvideo','-vsync','passthrough','-'],stdout=subprocess.PIPE)
    out=f'{ROOT}/build/pmf/{name}_en.h264'
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x272','-r','30000/1001','-i','-',
        '-c:v','libx264','-profile:v','main','-level:v','2.1','-pix_fmt','yuv420p','-refs','1','-bf','0','-g','59','-keyint_min','59','-sc_threshold','0',
        '-crf','16','-maxrate','2500k','-bufsize','2000k','-x264-params','aud=1:nal-hrd=vbr:force-cfr=1','-f','h264',out],stdin=subprocess.PIPE)
    fs=W*272*3; f=0; touched=0
    while True:
        buf=dec.stdout.read(fs)
        if len(buf)<fs: break
        if f<n and A[f].sum()>0:
            fr=np.frombuffer(buf,np.uint8).reshape(272,W,3).astype(np.float32)
            bar=fr[Y0:Y0+H]; bg=np.median(bar,axis=1,keepdims=True)
            bar=np.repeat(bg,W,axis=1)
            for k in np.nonzero(A[f])[0]:
                a,o=R[k]; al=float(A[f,k])
                bar=bar*(1-0.55*al*o[...,None])            # soft dark rim
                bar=bar*(1-al*a[...,None])+255*al*a[...,None]
            fr[Y0:Y0+H]=bar; buf=np.clip(fr,0,255).astype(np.uint8).tobytes(); touched+=1
        enc.stdin.write(buf); f+=1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(name,'frames',f,'captioned',touched,'->',out)
if __name__=='__main__': main(sys.argv[1])
