"""Map font-sheet cells (14x21, 36/row) to Unicode chars by matching against rendered system fonts.
Kanji block is aligned with a monotonic DP over JIS X 0208 kanji sorted by Unicode."""
import sys, numpy as np, json
sys.path.insert(0,'H:/work/antiphona_tl/tools'); import gim
from PIL import Image, ImageDraw, ImageFont
CW,CH,PER=14,21,36
x=open('H:/work/antiphona_tl/dec/MAP/21/m_021.p','rb').read()[0x5f560:]
im,_=gim.to_image(x); A=np.array(im)[:,:,3].astype(np.float32)/255
ncell=(A.shape[0]//CH)*PER
def cell(i):
    r,c=divmod(i,PER); return A[r*CH:(r+1)*CH, c*CW:(c+1)*CW]
cells=[cell(i) for i in range(ncell)]
fonts=[ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',13,index=0),ImageFont.truetype('C:/Windows/Fonts/YuGothM.ttc',13),ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',13)]
def feat(a):
    # blur + normalise, bounding-box independent: centre by mass
    ys,xs=np.nonzero(a>0.3)
    if len(ys)==0: return None
    a=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    img=Image.fromarray((a*255).astype(np.uint8)).resize((16,16),Image.BILINEAR)
    v=np.asarray(img,np.float32).ravel(); v-=v.mean(); n=np.linalg.norm(v)
    return v/n if n else None
def render(ch,f):
    I=Image.new('L',(28,28),0); ImageDraw.Draw(I).text((4,4),ch,font=f,fill=255)
    return np.asarray(I,np.float32)/255
cf=[feat(c) for c in cells]
def score(i,ch):
    if cf[i] is None: return -1
    best=-1
    for f in fonts:
        v=feat(render(ch,f))
        if v is not None: best=max(best,float(cf[i]@v))
    return best
if __name__=='__main__':
    # candidate kanji: JIS X 0208 level 1+2
    kan=[]
    for hi in range(0x30,0x75):
        for lo in range(0x21,0x7f):
            try: c=bytes([0x1b,0x24,0x42,hi,lo,0x1b,0x28,0x42]).decode('iso2022_jp')
            except: continue
            if len(c)==1: kan.append(c)
    kan=sorted(set(kan))
    k0,k1=int(sys.argv[1]),int(sys.argv[2])  # cell range of kanji block
    idx=list(range(k0,k1))
    # precompute candidate features (cache)
    KF=[]
    for ch in kan:
        KF.append([feat(render(ch,f)) for f in fonts])
    S=np.full((len(idx),len(kan)),-1.0,np.float32)
    for j,fs in enumerate(KF):
        M=np.stack([v if v is not None else np.zeros(256,np.float32) for v in fs])
        for ii,i in enumerate(idx):
            if cf[i] is not None: S[ii,j]=(M@cf[i]).max()
    # DP: strictly increasing assignment maximising sum
    n,m=S.shape; NEG=-1e9
    dp=np.full((n,m),NEG,np.float32); bp=np.zeros((n,m),np.int32)
    dp[0]=S[0]
    for i in range(1,n):
        pm=np.maximum.accumulate(np.concatenate([[NEG],dp[i-1][:-1]]))
        arg=np.zeros(m,np.int32); best=NEG; ba=0
        prev=dp[i-1]
        cur_best=NEG; cur_arg=0
        for j in range(m):
            arg[j]=cur_arg
            if j>0 and prev[j-1]>cur_best: cur_best=prev[j-1]; cur_arg=j-1
            arg[j]=cur_arg; pm[j]=cur_best
        dp[i]=pm+S[i]; bp[i]=arg
    j=int(dp[-1].argmax()); res=[0]*n
    for i in range(n-1,-1,-1):
        res[i]=j; j=bp[i,j]
    out={str(idx[i]):kan[res[i]] for i in range(n)}
    conf={str(idx[i]):float(S[i,res[i]]) for i in range(n)}
    json.dump({'map':out,'conf':conf},open('H:/work/antiphona_tl/font_kanji.json','w',encoding='utf-8'),ensure_ascii=False)
    print(''.join(out[str(i)] for i in idx))
    print('low conf:',sum(1 for v in conf.values() if v<0.6))
