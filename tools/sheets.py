"""Find all 512xN (N%21==0) 8bpp font sheets, label cells via a bitmap dictionary."""
import sys,os,re,json,hashlib,numpy as np
sys.path.insert(0,'H:/work/antiphona_tl/tools'); import gim
ROOT='H:/work/antiphona_tl'
def cells(A):
    return [A[(i//36)*21:(i//36+1)*21,(i%36)*14:(i%36+1)*14] for i in range((A.shape[0]//21)*36)]
def key(c): 
    b=(c>0x40).astype(np.uint8)
    return hashlib.md5(b.tobytes()).hexdigest() if b.any() else 'blank'
def all_sheets():
    out=[]
    for r,ds,fs in os.walk(ROOT+'/dec'):
        for f in fs:
            p=os.path.join(r,f).replace('\\','/'); x=open(p,'rb').read()
            for m in re.finditer(rb'MIG\.00\.1PSP',x):
                try:
                    blocks,img=gim.parse(x[m.start():]); info=img(blocks[4][0])
                except Exception: continue
                if info['w']==512 and info['h']%21==0 and info['fmt']==5:
                    im,_=gim.to_image(x[m.start():]); out.append((os.path.relpath(p,ROOT+'/dec').replace('\\','/'),m.start(),np.array(im)[:,:,3]))
    return out
if __name__=='__main__':
    cm=json.load(open(ROOT+'/charmap.json',encoding='utf-8'))
    import gim as G
    ref=[s for s in all_sheets()]
    refA=[A for p,o,A in ref if p=='MAP/21/m_021.p'][0]
    D={}
    for i,c in enumerate(cells(refA)):
        if str(i) in cm and key(c)!='blank': D.setdefault(key(c),cm[str(i)])
    res={}; unk=0; tot=0
    for p,o,A in ref:
        lab={}
        for i,c in enumerate(cells(A)):
            k=key(c)
            if k=='blank': continue
            tot+=1
            if k in D: lab[i]=D[k]
            else: lab[i]=None; unk+=1
        res[f'{p}@{o:x}']=lab
        print(p,hex(o),A.shape[0],'cells',len(lab),'unknown',sum(1 for v in lab.values() if v is None))
    json.dump(res,open(ROOT+'/sheet_labels.json','w',encoding='utf-8'),ensure_ascii=False)
    print('total',tot,'unknown',unk)
