"""English animated icon: ICON1.PMF with the Japanese logo replaced (fade timing kept)."""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); import pmf_mux
ROOT='H:/work/antiphona_tl'; W,H=144,80; SC,OX,OY=0.292,1.2,0.3
SRC=f'{ROOT}/iso/PSP_GAME/ICON1.PMF'
def warp(img):
    M=np.float32([[SC,0,OX],[0,SC,OY]])
    a=np.asarray(img.convert('RGBA')).astype(np.float32)
    pm=a.copy(); pm[...,:3]*=a[...,3:]/255
    o=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_AREA)
    al=o[...,3:]/255; rgb=o[...,:3]/np.maximum(al,1e-3); return np.dstack([rgb,o[...,3]])
def main():
    jp=warp(Image.open(f'{ROOT}/build/img_Title_41c20_2.png')); en=warp(Image.open(f'{ROOT}/build/logo_en.png'))
    m=cv2.dilate((jp[...,3]>3).astype(np.uint8)*255,np.ones((5,5),np.uint8)); core=jp[...,3]>200
    raw=subprocess.run(['ffmpeg','-v','quiet','-i',SRC,'-map','0:v','-pix_fmt','rgb24','-f','rawvideo','-vsync','passthrough','-'],capture_output=True,check=True).stdout
    F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); n=len(F)
    bgs=[cv2.inpaint(np.ascontiguousarray(f),m,7,cv2.INPAINT_TELEA) for f in F]
    vis=np.array([np.abs(F[i].astype(np.float32)-bgs[i])[core].mean() for i in range(n)])
    vis=np.clip(vis/np.median(vis[-20:]),0,1); vis[vis<0.08]=0; vis[:40]=0
    start=int(np.argmax(vis>0)); print('logo from frame',start)
    out=[]
    for i in range(n):
        if i<start-2: out.append(F[i]); continue
        a=en[...,3:]/255*vis[i]; fr=bgs[i].astype(np.float32)*(1-a)+en[...,:3]*a
        out.append(np.clip(fr,0,255).astype(np.uint8))
    es=f'{ROOT}/build/pmf/ICON1_en.h264'
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30000/1001','-i','-',
        '-c:v','libx264','-profile:v','main','-level:v','2.1','-pix_fmt','yuv420p','-refs','1','-bf','0','-g','59','-keyint_min','59','-sc_threshold','0',
        '-crf','14','-maxrate','1500k','-bufsize','1000k','-x264-params','aud=1:nal-hrd=vbr:force-cfr=1','-f','h264',es],input=np.stack(out).tobytes(),check=True)
    pmf_mux.main('ICON1',SRC,es,f'{ROOT}/build/sys/ICON1.PMF')
    Image.fromarray(np.concatenate([np.concatenate(out[k:k+4],1) for k in range(40,170,32)][:4],0)).resize((W*8,H*8)).save(f'{ROOT}/build/sys/icon1_preview.png')
if __name__=='__main__': main()
