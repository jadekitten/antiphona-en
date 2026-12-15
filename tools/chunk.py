"""next N untranslated unique strings in story-ish order -> tl/chunks/NNNN.json; prints numbered lines.
save: python chunk.py save NNNN file_with_'num<TAB>english'  -> tl/tm_NNNN.json"""
import json,sys,os,glob,re
sys.path.insert(0,os.path.dirname(__file__))
from jkey import jkey
ROOT='H:/work/antiphona_tl'; sys.stdout.reconfigure(encoding='utf-8')
ORDER=['MAP/21/','MAP/22/','MAP/23/','MAP/24/','MAP/25/','MAP/26/','MAP/27/','MAP/28/','MAP/29/','MAP/30/','MAP/32/','MAP/36/','MAP/37/','MAP/38/','MAP/39/','MAP/41/','MAP/0','MAP/1','d_/','Note.p','system.p']
def done():
    tm={}
    for p in glob.glob(ROOT+'/tl/tm*.json'): tm.update(json.load(open(p,encoding='utf-8')))
    return tm
def rank(id_):
    for i,o in enumerate(ORDER):
        if id_.startswith(o): return i
    return 99
if sys.argv[1]=='save':
    n=sys.argv[2]; src=json.load(open(f'{ROOT}/tl/chunks/{n}.json',encoding='utf-8')); out={}
    for line in open(sys.argv[3],encoding='utf-8'):
        if not line.strip(): continue
        k,_,v=line.rstrip('\n').partition('\t'); out[jkey(src[int(k)])]=v.replace('\\n','\n')
    json.dump(out,open(f'{ROOT}/tl/tm_{n}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    miss=[i for i,j in enumerate(src) if jkey(j) not in out]; print('saved',len(out),'missing',miss)
else:
    N=int(sys.argv[1]); tm=done()
    s=json.load(open(ROOT+'/script_jp.json',encoding='utf-8'))
    s.sort(key=lambda e:(rank(e['id']),e['id'].split('#')[0],int(e['id'].split('#')[1]),int(e['id'].split('#')[2])))
    todo=[]; seen=set()
    for e in s:
        j=e['jp']
        if jkey(j) in tm or j in seen or not j.strip(): continue
        seen.add(j); todo.append((e['id'],j))
    os.makedirs(ROOT+'/tl/chunks',exist_ok=True)
    n=f'{len(glob.glob(ROOT+"/tl/chunks/*.json")):04d}'
    chunk=todo[:N]; json.dump([j for i,j in chunk],open(f'{ROOT}/tl/chunks/{n}.json','w',encoding='utf-8'),ensure_ascii=False)
    print('chunk',n,'remaining after',len(todo)-len(chunk),'first id',chunk[0][0])
    for k,(i,j) in enumerate(chunk): print(f'{k}\t{j!r}'[0:400])
