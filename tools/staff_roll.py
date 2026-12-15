"""Credits movies (staffl/staffl2.pmf): rebuild the scrolling Japanese credits roll.
The roll scrolls up at V px/frame over a static parchment (screen x>=200). Writes build/staff/:
  bg.npy (screen-space RGB background, 272x280), roll.npy (RGB roll), text.npy (text strength), segs.json"""
import subprocess,json,numpy as np,sys
ROOT='H:/work/antiphona_tl'; V=1.3587; X0=200; F0,F1=300,7400
def frames(name,crop=True,start=0):
    vf=[f'crop=280:272:{X0}:0'] if crop else []
    cmd=['ffmpeg','-v','quiet','-i',f'{ROOT}/raw/Mov/{name}.pmf','-map','0:v']+(['-vf',','.join(vf)] if vf else [])+['-vsync','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE); w=280 if crop else 480; sz=272*w*3; f=0
    while True:
        b=p.stdout.read(sz)
        if len(b)<sz: break
        yield f,np.frombuffer(b,np.uint8).reshape(272,w,3); f+=1
def off(f): return int(round(V*f))
def main(name='staffl'):
    L=off(F1)+272+4; acc=np.zeros((L,280,3),np.float32); cnt=np.zeros((L,1,1),np.float32); S=[]
    for f,F in frames(name):
        if F0<=f<F1:
            r=off(f); acc[r:r+272]+=F; cnt[r:r+272]+=1
            if f%23==0: S.append(F)
    bg=np.median(np.stack(S).astype(np.float32),0); roll=acc/np.maximum(cnt,1)
    accb=np.zeros((L,280,3),np.float32)
    for f in range(F0,F1): r=off(f); accb[r:r+272]+=bg
    rbg=accb/np.maximum(cnt,1)
    text=np.abs(roll-rbg).max(2)
    np.save(f'{ROOT}/build/staff/bg.npy',bg); np.save(f'{ROOT}/build/staff/roll.npy',roll.astype(np.float32)); np.save(f'{ROOT}/build/staff/rollbg.npy',rbg); np.save(f'{ROOT}/build/staff/text.npy',text)
    # segments: lines by row profile, then x clusters (gap > 14 px)
    m=text>28; rows=m.sum(1)>0; segs=[]; y=0
    while y<L:
        if rows[y]:
            y1=y
            while y1+1<L and rows[y1+1:y1+3].any(): y1+=1
            cols=np.where(m[y:y1+1].any(0))[0]; s=cols[0]
            for a,b in zip(cols,np.r_[cols[1:],10**6]):
                if b-a>14: segs.append(dict(id=len(segs),y0=int(y),y1=int(y1),x0=int(s),x1=int(a))); s=b
            y=y1+1
        else: y+=1
    json.dump(segs,open(f'{ROOT}/build/staff/segs.json','w'),indent=0); print('roll',L,'segments',len(segs))
if __name__=='__main__': main(*sys.argv[1:])
