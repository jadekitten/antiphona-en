import sys, json, numpy as np
sys.path.insert(0,'H:/work/antiphona_tl/tools'); sys.stdout.reconfigure(encoding='utf-8')
import font_ocr as F
def dp_align(idx,cands):
    KF=[[F.feat(F.render(ch,f)) for f in F.fonts] for ch in cands]
    S=np.full((len(idx),len(cands)),-1.0,np.float32)
    for j,fs in enumerate(KF):
        M=np.stack([v if v is not None else np.zeros(256,np.float32) for v in fs])
        for ii,i in enumerate(idx):
            if F.cf[i] is not None: S[ii,j]=(M@F.cf[i]).max()
    n,m=S.shape; NEG=-1e9
    prev=S[0].copy(); bps=[]
    for i in range(1,n):
        pm=np.concatenate([[NEG],np.maximum.accumulate(prev)[:-1]])
        am=np.concatenate([[0],np.array([0]+list(np.maximum.accumulate(prev)))[:-1]]) # placeholder
        # argmax of prefix
        best=np.maximum.accumulate(prev); arg=np.zeros(m,np.int64); cur=-1;cv=NEG
        for j in range(m):
            if prev[j]>cv: cv=prev[j]; cur=j
            arg[j]=cur
        argp=np.concatenate([[0],arg[:-1]])
        cur=pm+S[i]; bps.append(argp); prev=cur
    j=int(prev.argmax()); res=[0]*n; res[-1]=j
    for i in range(n-1,0,-1):
        j=int(bps[i-1][j]); res[i-1]=j
    return {idx[i]:(cands[res[i]],float(S[i,res[i]])) for i in range(n)}
def jis_chars(rows):
    out=[]
    for hi in rows:
        for lo in range(0x21,0x7f):
            try: c=bytes([0x1b,0x24,0x42,hi,lo,0x1b,0x28,0x42]).decode('iso2022_jp')
            except: continue
            if len(c)==1: out.append(c)
    return out
if __name__=='__main__':
    res={}
    hira=[chr(c) for c in range(0x3041,0x3094)]
    kata=[chr(c) for c in range(0x30a1,0x30f7)]
    kan=sorted(set(jis_chars(range(0x30,0x75))))
    a,b,c,d=map(int,sys.argv[1:5])  # hira start, kata start, kanji start, kanji end(excl)
    res.update(dp_align(list(range(a,b)),hira))
    res.update(dp_align(list(range(b,c-2)),kata))
    res.update(dp_align(list(range(c,d)),kan))
    json.dump({k:v for k,v in res.items()},open('H:/work/antiphona_tl/font_auto.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    for blk in ((a,b),(b,c-2),(c,d)):
        print(''.join(res[i][0] for i in range(*blk)))
    low=[(i,res[i]) for i in res if res[i][1]<0.55]; print('low',len(low))
