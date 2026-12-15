import sys,json,numpy as np
sys.path.insert(0,'H:/work/antiphona_tl/tools'); sys.stdout.reconfigure(encoding='utf-8')
import sheets as S, font_ocr as F, font_map as FM
ROOT='H:/work/antiphona_tl'
lab=json.load(open(ROOT+'/sheet_labels.json',encoding='utf-8'))
allchars=sorted(set(FM.jis_chars(range(0x21,0x75))))  # all JIS X 0208 incl. symbols/kana
sheets={f'{p}@{o:x}':A for p,o,A in S.all_sheets()}
D={}  # bitmap key -> label (grows)
for name,A in sheets.items():
    for i,c in enumerate(S.cells(A)):
        v=lab[name].get(str(i))
        if v: D[S.key(c)]=v
def featc(c): return F.feat(c.astype(np.float32)/255)
cache={}
def cfeat(ch):
    if ch not in cache: cache[ch]=[F.feat(F.render(ch,f)) for f in F.fonts]
    return cache[ch]
review=[]
for name,A in sheets.items():
    C=S.cells(A); L=lab[name]
    idx=sorted(int(k) for k in L)
    for k in idx:
        if L[str(k)] is not None: continue
        key=S.key(C[k])
        if key in D: L[str(k)]=D[key]; continue
        # neighbours
        lo=max([j for j in idx if j<k and L[str(j)]], default=None)
        hi=min([j for j in idx if j>k and L[str(j)]], default=None)
        a=ord(L[str(lo)][0]) if lo is not None else 0
        b=ord(L[str(hi)][0]) if hi is not None else 0x10ffff
        cands=[ch for ch in allchars if a<ord(ch)<b] or allchars
        f=featc(C[k])
        if f is None: continue
        best=max(cands,key=lambda ch:max((f@v) for v in cfeat(ch) if v is not None) if any(v is not None for v in cfeat(ch)) else -1)
        sc=max((f@v) for v in cfeat(best) if v is not None)
        L[str(k)]=best; D[key]=best
        review.append((name,k,best,float(sc),len(cands)))
json.dump(lab,open(ROOT+'/sheet_labels.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump(review,open(ROOT+'/review_queue.json','w',encoding='utf-8'),ensure_ascii=False)
print('auto-filled',len(review),'unique; low conf',sum(1 for r in review if r[3]<0.6))
