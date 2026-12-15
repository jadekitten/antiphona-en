"""Natural-English pass helper.
  natpass.py show START COUNT      print effective translations (id|jp|en), newline shown as /
  natpass.py set FILE              apply {id: new_en} from a JSON file into tl/tm_znat.json
Ids index the unique JP keys in tm order (tm_0000..tm_0061), so they are stable between runs.
tm_znat.json sorts after tm_zfit and before tm_zreview (hand-reviewed lines keep priority)."""
import sys,json,glob,os
sys.path.insert(0,os.path.dirname(__file__))
from jkey import jkey
ROOT='H:/work/antiphona_tl'
sys.stdout.reconfigure(encoding='utf-8')
def load():
    keys=[]; base={}; seen=set()
    for p in sorted(glob.glob(ROOT+'/tl/tm_0*.json')):
        for k,v in json.load(open(p,encoding='utf-8')).items():
            if k not in seen: seen.add(k); keys.append(k)
            base[k]=v
    eff=dict(base)
    for p in sorted(glob.glob(ROOT+'/tl/tm_z*.json')): eff.update(json.load(open(p,encoding='utf-8')))
    return keys,eff
def jp_text():
    """jkey -> Japanese, from the local (uncommitted) script dump."""
    return {jkey(e['jp']):e['jp'] for e in json.load(open(ROOT+'/script_jp.json',encoding='utf-8'))}
if __name__=='__main__':
    keys,eff=load()
    if sys.argv[1]=='show':
        a,n=int(sys.argv[2]),int(sys.argv[3]); J=jp_text()
        for i in range(a,min(a+n,len(keys))):
            k=keys[i]; print(f"{i}|{J.get(k,k).replace(chr(10),'/')}|{eff[k].replace(chr(10),'/')}")
        print('total',len(keys))
    elif sys.argv[1]=='set':
        p=ROOT+'/tl/tm_znat.json'; z=json.load(open(p,encoding='utf-8')) if os.path.exists(p) else {}
        new=json.load(open(sys.argv[2],encoding='utf-8'))
        for i,v in new.items(): z[keys[int(i)]]=v
        json.dump(z,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('znat',len(z))
