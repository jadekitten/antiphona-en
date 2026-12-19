"""Shorten overflowing lines.  fit.py N  -> print next N;  fit.py save FILE -> check + store in tl/tm_zzfit.json"""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__)); sys.stdout.reconfigure(encoding='utf-8')
import insert
from jkey import jkey
ROOT='H:/work/antiphona_tl'; Z=ROOT+'/tl/tm_zzfit.json'; B=ROOT+'/build/fit_batch.json'  # tm_zzfit sorts last: overrides tm_znat/tm_zreview
z=json.load(open(Z,encoding='utf-8')) if os.path.exists(Z) else {}
O=json.load(open(ROOT+'/build/overflow.json',encoding='utf-8'))
items={}
for o in O:
    it=items.setdefault(o['jp'],dict(jp=o['jp'],en=o['en'],maxw=o['maxw'],lim=o['lim'],joined=o.get('joined'),ids=[]))
    it['maxw']=min(it['maxw'],o['maxw']); it['lim']=min(it['lim'],o['lim']); it['ids'].append(o['id'])
def fits(t,it):
    L=insert.wrap(t,it['maxw']); W=insert.M.width
    if len(L)>it['lim'] or any(W(l)>it['maxw'] for l in L if ' ' not in l): return False
    if it.get('joined') and sum(W(l) for l in L)+W(' ')*(len(L)-1)>it['joined']: return False
    return True
if sys.argv[1]=='save':
    batch=json.load(open(B,encoding='utf-8')); bad=[]
    for line in open(sys.argv[2],encoding='utf-8'):
        if '\t' not in line: continue
        n,t=line.rstrip('\n').split('\t',1); it=batch[int(n)]; t=t.replace('\\n','\n')
        if fits(t,it): z[jkey(it['jp'])]=t
        else: bad.append((n,t,[insert.M.width(l) for l in insert.wrap(t,it['maxw'])],it['maxw'],it['lim']))
    json.dump(z,open(Z,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print('saved',len(z),'bad',len(bad))
    for b in bad: print(*b)
else:
    todo=[it for jp,it in items.items() if jkey(jp) not in z and not fits(it['en'],it)]
    batch=todo[:int(sys.argv[1])]; json.dump(batch,open(B,'w',encoding='utf-8'),ensure_ascii=False)
    print('remaining',len(todo))
    for i,it in enumerate(batch):
        print(f"{i}\t[{it['lim']}x{it['maxw']}{'/'+str(it['joined']) if it['joined'] else ''}] {it['jp']!r}\n\t{it['en']!r}")
