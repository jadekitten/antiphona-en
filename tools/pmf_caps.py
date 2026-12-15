"""Find burned-in lyric captions in a PMF movie's bottom bar (rows 248-271).
usage: pmf_caps.py NAME -> build/pmf/NAME_caps.json (+ _caps.png strips, _alpha.npy per-frame weights)"""
import sys,subprocess,json,numpy as np
from PIL import Image,ImageDraw
ROOT='H:/work/antiphona_tl'; Y0,H=248,24
def bars(name):
    p=subprocess.run(['ffmpeg','-v','quiet','-i',f'{ROOT}/raw/Mov/{name}.pmf','-map','0:v','-vf',f'crop=480:{H}:0:{Y0}','-pix_fmt','gray','-f','rawvideo','-vsync','passthrough','-'],capture_output=True,check=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,H,480).astype(np.float32)
def main(name):
    B=bars(name); n=len(B)
    D=np.abs(B-np.median(B,axis=2,keepdims=True))          # text energy over row background
    E=(D>40).sum(axis=(1,2))
    ch=np.r_[1e9,np.abs(D[1:]-D[:-1]).mean(axis=(1,2))]
    stable=(E>25)&(ch<0.04*np.maximum(D.mean(axis=(1,2)),1e-3)+0.6)
    runs=[]; f=0
    while f<n:
        if stable[f]:
            g=f
            while g+1<n and stable[g+1]: g+=1
            if g-f>=4: runs.append([f,g])
            f=g+1
        else: f+=1
    def rep(r): return np.median(D[r[0]:r[1]+1],axis=0)
    def corr(a,b): a=a.ravel()-a.mean(); b=b.ravel()-b.mean(); return float(a@b/np.sqrt((a@a)*(b@b)+1e-9))
    caps=[]
    for r in runs:
        R=rep(r)
        if caps and corr(caps[-1]['R'],R)>0.93: caps[-1]['runs'].append(r); continue
        caps.append(dict(runs=[r],R=R))
    K=len(caps); A=np.zeros((n,K),np.float32)
    Rs=[c['R'].ravel()/max(1,(c['R']*(c['R']>60)).sum()/max(1,(c['R']>60).sum())) for c in caps]
    for f in range(n):
        if E[f]<10: continue
        # nearest captions in time
        cand=sorted(range(K),key=lambda k:min(abs(f-c) for r in caps[k]['runs'] for c in r))[:2]
        M=np.stack([Rs[k] for k in cand],1); x,*_=np.linalg.lstsq(M,D[f].ravel(),rcond=None)
        for k,v in zip(cand,x): A[f,k]=np.clip(v,0,1)
    A[A<0.05]=0
    out=[]
    for k,c in enumerate(caps):
        nz=np.nonzero(A[:,k])[0]
        out.append(dict(start=int(nz[0]) if len(nz) else c['runs'][0][0],end=int(nz[-1]) if len(nz) else c['runs'][-1][1],runs=c['runs'],jp='',en=''))
    np.save(f'{ROOT}/build/pmf/{name}_alpha.npy',A)
    json.dump(out,open(f'{ROOT}/build/pmf/{name}_caps.json','w'),ensure_ascii=False,indent=0)
    W=Image.new('L',(480,(H+14)*K),0); dr=ImageDraw.Draw(W)
    for i,c in enumerate(caps):
        W.paste(Image.fromarray(np.clip(c['R'],0,255).astype(np.uint8)),(0,i*(H+14)+12))
        s=out[i]; dr.text((2,i*(H+14)),f"{i}: {s['start']}-{s['end']} ({(s['end']-s['start']+1)/29.97:.1f}s)",fill=160)
    W.save(f'{ROOT}/build/pmf/{name}_caps.png'); print(name,n,'frames',K,'captions')
if __name__=='__main__': main(sys.argv[1])
