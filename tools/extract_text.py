"""Extract all dialogue strings (u32: lo=flag, hi=glyph code) from decompressed files.
String = run of entries; control entries have lo==1: hi==0 -> end, hi==2 -> newline."""
import os,sys,json,struct,re,numpy as np
sys.stdout.reconfigure(encoding='utf-8')
ROOT='H:/work/antiphona_tl'
lab=json.load(open(ROOT+'/sheet_labels.json',encoding='utf-8'))
sheets_by_file={}
for k,v in lab.items():
    f,o=k.rsplit('@',1); sheets_by_file.setdefault(f,[]).append((int(o,16),{int(a):b for a,b in v.items()}))
def runs(x):
    n=len(x)//4; a=np.frombuffer(x[:n*4],dtype='<u4'); lo=a&0xffff; hi=a>>16
    ok=((lo==0)&(hi<900))|((lo==1)&(hi<8))
    i=0; out=[]
    while i<n:
        if ok[i]:
            j=i
            while j<n and ok[j]: 
                j+=1
                if lo[j-1]==1 and hi[j-1]==0: break
            if lo[j-1]==1 and hi[j-1]==0 and j-i>=3 and (lo[i:j]==0).sum()>=2:
                out.append((i*4,[(int(lo[k]),int(hi[k])) for k in range(i,j)]))
            i=j
        else: i+=1
    return out
def score(ent,tab):
    s=0;bad=0
    for lo,hi in ent:
        if lo: continue
        c=tab.get(hi)
        if c is None: bad+=1
        elif '\u3041'<=c<='\u3093': s+=2
        elif c in '、。！？…「」': s+=1
    return s-5*bad
def decode(ent,tab):
    t=''
    for lo,hi in ent:
        if lo==1: t+={0:'',2:'\n'}.get(hi,f'<C{hi}>')
        else: t+=tab.get(hi) or ('　' if hi not in tab else f'<{hi}>')
    return t
if __name__=='__main__':
    allout=[]; total_chars=0
    for r,ds,fs in os.walk(ROOT+'/dec'):
        for f in fs:
            p=os.path.join(r,f); rel=os.path.relpath(p,ROOT+'/dec').replace('\\','/')
            if rel not in sheets_by_file or rel.startswith('MAP/99'): continue
            x=open(p,'rb').read(); tabs=sheets_by_file[rel]
            for off,ent in runs(x):
                if sum(1 for lo,hi in ent if lo==0)<2: continue
                best=max(tabs,key=lambda t:score(ent,t[1]))
                if score(ent,best[1])<=0: continue
                txt=decode(ent,best[1]); total_chars+=len(txt)
                allout.append({'file':rel,'off':off,'sheet':best[0],'n':len(ent),'jp':txt})
    json.dump(allout,open(ROOT+'/script_jp.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print('strings',len(allout),'chars',total_chars)
    from collections import Counter
    print(Counter(e['file'] for e in allout).most_common(40))
