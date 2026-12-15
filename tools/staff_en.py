"""English staff-roll movies.
The credits roll (built by staff_roll.py) scrolls up over a static parchment at V px/frame. For every
frame the Japanese text is removed (static background + smoothed per-frame correction, so fades and
scene edges survive) and the English roll from tl/video/staff_credits.json is drawn at the same offset,
scaled by the frame's measured text contrast (follows fades).
usage: staff_en.py [preview|NAME...]   NAME = staffl / staffl2 -> build/pmf/NAME_en.h264"""
import sys,os,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(__file__)); from staff_roll import V,X0,off,ROOT
S=4; FONT='C:/Windows/Fonts/arialbd.ttf'; FONTN='C:/Windows/Fonts/LiberationSansNarrow-Bold.ttf'
def colors(roll,text,s):
    t=text[s['y0']:s['y1']+1,s['x0']:s['x1']+1]; r=roll[s['y0']:s['y1']+1,s['x0']:s['x1']+1]
    return np.median(r[t>0.75*t.max()],0)
def fit_font(txt,size,maxw):
    for fn,sz in [(FONT,size),(FONT,size-1),(FONTN,size+1),(FONTN,size)]+[(FONTN,size-k) for k in range(1,5)]:
        f=ImageFont.truetype(fn,sz*S)
        if f.getlength(txt)/S<=maxw: return f
    return f
def build_layer():
    roll=np.load(f'{ROOT}/build/staff/roll.npy'); text=np.load(f'{ROOT}/build/staff/text.npy')
    C=json.load(open(f'{ROOT}/tl/video/staff_credits.json',encoding='utf-8')); L=len(roll)
    lines={}
    for s in C: lines.setdefault(s['y0'],[]).append(s)
    big=Image.new('RGBA',(280*S,L*S),(0,0,0,0)); d=ImageDraw.Draw(big)
    for s in C:
        en=s['en']
        if not en or en=='_': continue
        col=tuple(int(v) for v in colors(roll,text,s)); red=col[0]-col[1]>66
        h=s['y1']-s['y0']+1; song=en.startswith('"')
        same=[o for o in lines[s['y0']] if o is not s and o['en'] not in ('','_')]
        if red and not song: size=16
        elif song: size=14
        else: size=13
        cy=(s['y0']+s['y1']+1)/2
        if same and s['x1']<135: mode,ax='r',s['x1']+1; maxw=ax-4
        elif same or (s['x0']>=140 and not red): mode,ax='l',s['x0']; maxw=276-ax
        else: mode,ax='m',(s['x0']+s['x1']+1)/2; maxw=268; ax=min(max(ax,4+maxw/2),276-maxw/2)
        f=fit_font(en,size,maxw); w=f.getlength(en)/S
        anchor={'l':'lm','r':'rm','m':'mm'}[mode]
        d.text((ax*S,cy*S),en,font=f,fill=col+(255,),anchor=anchor)
        if red and not song:            # header underline, like the original
            x0=ax-w/2-8; x1=ax+w/2+8; uy=s['y1']+3
            d.rectangle([x0*S,uy*S,x1*S,(uy+2)*S-1],fill=col+(255,))
    lay=np.asarray(big.resize((280,L),Image.LANCZOS)).astype(np.float32)
    np.save(f'{ROOT}/build/staff/en_layer.npy',lay); return lay
def mask():
    text=np.load(f'{ROOT}/build/staff/text.npy')
    box=np.zeros(text.shape,np.uint8)       # only inside the credit lines (scenery on the left also differs)
    for s in json.load(open(f'{ROOT}/tl/video/staff_credits.json',encoding='utf-8')):
        box[max(0,s['y0']-3):s['y1']+4,max(0,s['x0']-3):s['x1']+4]=1
    m=((text>9)&(box>0)).astype(np.uint8); m=cv2.dilate(m,np.ones((5,5),np.uint8))&box
    return m.astype(np.float32)
def process(F,f,bg,M,T,lay):
    """F: full 272x480x3 float frame."""
    r=off(f); L=len(M)
    if r>=L: return F
    m=np.zeros((272,280),np.float32); n=min(272,L-r); m[:n]=M[r:r+n]
    if m.sum()==0 and (lay[r:r+n,:,3].sum() if n>0 else 0)==0: return F
    R=F[:,X0:]; w=1-m
    D=(R-bg)*w[...,None]
    num=cv2.GaussianBlur(D,(0,0),4); den=cv2.GaussianBlur(w,(0,0),4)[...,None]
    clean=bg+num/np.maximum(den,1e-3)
    out=R*(1-m[...,None])+clean*m[...,None]
    t=np.zeros((272,280,3),np.float32); t[:n]=T[r:r+n]
    tt=(t*t).sum()
    k=float(np.clip(((R-clean)*t).sum()/tt,0,1.2)) if tt>1e4 else 1.0
    E=np.zeros((272,280,4),np.float32); E[:n]=lay[r:r+n]
    a=(E[...,3:]/255)*k
    out=out*(1-a)+E[...,:3]*a
    F=F.copy(); F[:,X0:]=out; return F
def run(name,preview=None):
    bg=np.load(f'{ROOT}/build/staff/bg.npy'); M=mask()
    roll=np.load(f'{ROOT}/build/staff/roll.npy'); rbg=np.load(f'{ROOT}/build/staff/rollbg.npy'); T=(roll-rbg)*M[...,None]
    lay=build_layer()
    dec=subprocess.Popen(['ffmpeg','-v','quiet','-i',f'{ROOT}/raw/Mov/{name}.pmf','-map','0:v','-pix_fmt','rgb24','-f','rawvideo','-vsync','passthrough','-'],stdout=subprocess.PIPE)
    enc=None
    if preview is None:
        out=f'{ROOT}/build/pmf/{name}_en.h264'; os.makedirs(os.path.dirname(out),exist_ok=True)
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x272','-r','30000/1001','-i','-',
            '-c:v','libx264','-profile:v','main','-level:v','2.1','-pix_fmt','yuv420p','-refs','1','-bf','0','-g','59','-keyint_min','59','-sc_threshold','0',
            '-crf','18','-maxrate','2500k','-bufsize','2000k','-x264-params','aud=1:nal-hrd=vbr:force-cfr=1','-f','h264',out],stdin=subprocess.PIPE)
    fs=480*272*3; f=0; shots=[]
    while True:
        buf=dec.stdout.read(fs)
        if len(buf)<fs: break
        if preview is None or f in preview:
            F=np.frombuffer(buf,np.uint8).reshape(272,480,3).astype(np.float32)
            G=process(F,f,bg,M,T,lay); b=np.clip(G+0.5,0,255).astype(np.uint8)
            if preview is not None: shots.append(np.concatenate([F.astype(np.uint8),b],1))
            else: enc.stdin.write(b.tobytes())
        f+=1
        if preview is not None and f>max(preview): break
    dec.stdout.close(); dec.wait()
    if enc: enc.stdin.close(); enc.wait(); print(name,'frames',f,'->',out)
    return shots
if __name__=='__main__':
    a=sys.argv[1:] or ['staffl','staffl2']
    if a[0]=='preview':
        fr=[int(x) for x in a[1:]] or [700,1500,2600,3600,4400,5300,6200,7000]
        sh=run('staffl',set(fr)); Image.fromarray(np.concatenate(sh,0)).save(f'{ROOT}/build/staff/preview.png'); print('preview',len(sh))
    else:
        for n in a: run(n)
