"""Exact script dump: every FONTSTLB string decoded with the FONTDATF of the same font group."""
import os,sys,json; sys.path.insert(0,os.path.dirname(__file__))
import pack,fontstlb,fontdatf
ROOT='H:/work/antiphona_tl'
def groups(P):
    """yield (gim_idx, datf_idx, stlb_idx)"""
    for i in range(P.k):
        if P.entry(i)[:8]==b'FONTSTLB':
            # nearest preceding FONTDATF and GIM
            j=max(x for x in range(i) if P.entry(x)[:8]==b'FONTDATF')
            g=max(x for x in range(j) if P.entry(x)[:4]==b'MIG.')
            yield g,j,i
CTL={0:'',2:'\n'}
def decode(ent,glyphs):
    t=''
    for lo,hi in ent:
        if lo==1: t+=CTL.get(hi,f'{{C{hi}}}')
        elif lo==0: t+=chr(glyphs[hi][3]) if hi<len(glyphs) else f'{{G{hi}}}'
        else: t+=f'{{X{lo}:{hi}}}'
    return t
def text_files():
    for r,ds,fs in os.walk(ROOT+'/dec'):
        for f in fs:
            p=os.path.join(r,f); x=open(p,'rb').read()
            if b'FONTSTLB' in x: yield os.path.relpath(p,ROOT+'/dec').replace('\\','/'),x
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    out=[]; bad=[]
    for rel,x in sorted(text_files()):
        try: P=pack.Pack(x)
        except Exception as e: bad.append(rel); continue
        for g,j,i in groups(P):
            F=fontdatf.parse(P.entry(j)); T=fontstlb.parse(P.entry(i))
            for k,ent in enumerate(T['strs']):
                out.append({'id':f'{rel}#{i}#{k}','jp':decode(ent,F['glyphs'])})
    json.dump(out,open(ROOT+'/script_jp.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    from collections import Counter
    uniq=Counter(e['jp'] for e in out)
    print('strings',len(out),'unique',len(uniq),'chars(unique)',sum(len(s) for s in uniq),'not parsed',bad)
