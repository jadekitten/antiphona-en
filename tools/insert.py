"""Insert English into every text file.
Translations: tl/*.json  -> {"<id>": "english"}  and tl/tm*.json {jkey(japanese): "english"} (see jkey.py) (applies to all identical strings).
Output: build/dec/<file> (uncompressed) and build/files/<file> (re-OOCH'd if the original was)."""
import os,sys,json,re,struct,glob,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import pack,fontstlb,fontdatf,gim,en_font,dump_script
from jkey import jkey
ROOT='H:/work/antiphona_tl'
OOCH=ROOT+'/tools/c/ooch.exe'
TOK=re.compile(r'\{(?:C(\d+)|X(\d+):(\d+)|G(\d+))\}')
def load_tl():
    ids={}; tm={}
    for p in sorted(glob.glob(ROOT+'/tl/*.json')):
        d=json.load(open(p,encoding='utf-8'))
        (tm if os.path.basename(p).startswith('tm') else ids).update({k:v for k,v in d.items() if v})
    return ids,tm
# ---------- GIM pixel access ----------
def gim_get(g):
    b,img=gim.parse(g); im=img(b[4][0]); pl=img(b[5][0])
    W,H=im['w'],im['h']; hh=((H+7)//8)*8
    raw=g[im['data']:im['data']+W*hh]
    lin=np.frombuffer(gim._unswizzle(raw,W,hh) if im['order']==1 else raw,np.uint8).reshape(hh,W).copy()
    pal_a=np.array([g[pl['data']+4*i+3] for i in range(256)],np.int32)
    return lin,pal_a,im
def gim_resize(g,newH):
    """grow/shrink an 8bpp GIM whose image block is the last child of block 3 (checked)"""
    b,img=gim.parse(g); im=img(b[4][0]); o4=b[4][0]; o3=b[3][0]; o2=b[2][0]
    W=im['w']; old=W*((im['h']+7)//8*8); new=W*((newH+7)//8*8); dl=new-old
    s4=struct.unpack_from('<I',g,o4+4)[0]; assert o4+s4==o3+struct.unpack_from('<I',g,o3+4)[0], 'image block not last'
    h=o4+struct.unpack_from('<I',g,o4+12)[0]
    pix=im['data']
    out=bytearray(g[:pix+min(old,new)])+bytearray(max(dl,0))+bytearray(g[pix+old:])
    struct.pack_into('<H',out,h+0x0a,newH)
    struct.pack_into('<I',out,h+0x20,struct.unpack_from('<I',g,h+0x20)[0]+dl)
    for o in (o4,):
        struct.pack_into('<I',out,o+4,s4+dl); struct.pack_into('<I',out,o+8,s4+dl)
    for o in (o3,o2): struct.pack_into('<I',out,o+4,struct.unpack_from('<I',g,o+4)[0]+dl)
    return bytes(out)
def gim_put(g,lin,im):
    W=im['w']; hh=lin.shape[0]; out=bytearray()
    if im['order']==1:
        for by in range(hh//8):
            for bx in range(W//16):
                for y in range(8): out+=lin[by*8+y,bx*16:bx*16+16].tobytes()
    else: out=lin.tobytes()
    g=bytearray(g); g[im['data']:im['data']+len(out)]=out; return bytes(g)
# ---------- wrapping ----------
class Metrics:
    def __init__(s): s.cache={}
    def g(s,ch):
        if ch not in s.cache: s.cache[ch]=en_font.glyph(ch)
        return s.cache[ch]
    def width(s,txt): return sum(sum(s.g(ch)[1:]) for ch in TOK.sub('00',txt))
M=Metrics()
OVER=[]
BAR_GROUPS=(9,12,18,21,24)   # system.p groups whose descriptions also show in the one-line help bar
BAR_W=440      # visible width of the help bar
BAR_CH=62      # the help bar shows at most 63 characters, counting the line break (measured in-game with a ruler
               # string; it doesn't scroll). Longer text is silently cut, however narrow it is.
ACC_W=122      # accessory / doll-song names (group 12, 271..406): the Equip and Dolls lists put a count right after
TARGET_W=150   # Target column on the Create Melody Cards page (group 27, 10..23)
SKILL_W=300    # skill, special and status descriptions (18, 21, 24) also sit in a ~303-wide box on the status page
NAME_JP=170    # a one-line JP string this narrow in groups 9/12 is a name (list column), not a description
NAME_W=150     # widest name that fits the equipment slot panel
WORDS_W=165    # Words list column (Note.p #2 titles)
PROFILE_W=180  # character profile fields (Note.p #5, 396 and up)
DIALOG_W=290   # usable width of the 2-line dialogue box, in font units
def wrap(text,maxw):
    out=[]
    for para in text.split('\n'):
        body=para.lstrip(' '); lead=para[:len(para)-len(body)]   # keep leading spaces (" EXP gained!" after a number)
        line=''
        for i,w in enumerate(body.split(' ')):
            cand=(line+' '+w) if line else (lead+w if i==0 else w)
            if M.width(cand)<=maxw or not line: line=cand
            else: out.append(line); line=w
        out.append(line)
    return out
# ---------- per font group ----------
def jp_joined_width(ent,F):
    w=0
    for lo,hi in ent:
        if lo==0 and hi<len(F['glyphs']): a,b,c=F['glyphs'][hi][:3]; w+=a+b+c
    return w
def jp_line_width(ent,F):
    best=cur=0
    for lo,hi in ent:
        if lo==1 and hi==2: best=max(best,cur); cur=0
        elif lo==0 and hi<len(F['glyphs']): a,b,c=F['glyphs'][hi][:3]; cur+=a+b+c
    return max(best,cur)
def process_group(rel,P,gi,fi,si,ids,tm,report):
    g=P.entry(gi); F=fontdatf.parse(P.entry(fi)); T=fontstlb.parse(P.entry(si))
    lin,pal_a,im=gim_get(g)
    ws=sorted(jp_line_width(e,F) for e in T['strs']); p95=ws[int(len(ws)*.95)] if ws else 200
    def nlines(e):   # line breaks, ignoring trailing ones (they don't add a visible line)
        e=list(e)
        while e and tuple(e[-1]) in ((1,2),(1,0)): e.pop()
        return 1+sum(1 for lo,hi in e if (lo,hi)==(1,2))
    maxlines=max(nlines(e) for e in T['strs'])
    w3=max([jp_line_width(e,F) for e in T['strs'] if nlines(e)>=3] or [0])   # widest 3+-line string (quest board)
    best=np.array([int(np.argmin(np.abs(pal_a-a))) for a in range(256)],np.uint8)
    old_alpha=pal_a[lin].astype(np.uint8)
    newg=[]; key2idx={}
    def add(key,cell,a,b,c,u):
        if key not in key2idx: key2idx[key]=len(newg); newg.append((cell,a,b,c,u))
        return key2idx[key]
    def oldcell(i):
        r,col=divmod(i,36); return old_alpha[r*21:(r+1)*21,col*14:(col+1)*14]
    a0,b0,c0,u0,_=F['glyphs'][0]; add(('old',0),oldcell(0),a0,b0,c0,u0)
    new_strs=[]; ntl=0
    for k,ent in enumerate(T['strs']):
        sid=f'{rel}#{si}#{k}'; jp=dump_script.decode(ent,F['glyphs'])
        en=ids.get(sid, tm.get(jkey(jp)))
        if en is None:   # keep Japanese, remap glyphs
            ne=[]
            for lo,hi in ent:
                if lo==0 and hi<len(F['glyphs']):
                    a,b,c,u,_=F['glyphs'][hi]; ne.append((0,add(('old',hi),oldcell(hi),a,b,c,u)))
                else: ne.append((lo,hi))
            new_strs.append(ne); continue
        ntl+=1
        jl=1+jp.rstrip('\n').count('\n'); own=jp_line_width(ent,F); joined=None; bar=False
        sidx=k
        if rel.startswith(('MAP/','d_/')):
            # Map/event text: the group mixes dialogue with wider UI text (quest board, notices), so size each
            # line by its own Japanese: lines that fit the dialogue box get its width (290) and 2 lines; wider
            # or 3+-line strings keep the Japanese width and line count; short one-liners (choices) stay 1 line.
            if jl>=3: maxw=max(own,w3); lim=jl                            # quest board etc.
            elif jl==1 and own>440: maxw=own; lim=1; bar=True                       # wide one-line UI (quest details, books)
            else: maxw=max(DIALOG_W,min(own,380)); lim=1 if (jl==1 and own<80) else 2   # dialogue box; tiny = choice
        else:
            maxw=max(own,290) if 240<=p95<=280 else max(own,p95,120)
            lim=(jl if jl==1 and own<p95/2 else max(jl,maxlines))
        if rel=='system.p' and si in BAR_GROUPS:
            # Menu help bar: one line about BAR_W wide that shows a multi-line string with its lines joined.
            isname=(sidx<439) if si==12 else (own<=NAME_JP and '。' not in jp)   # group 12: names 0..438, descriptions after
            if jl==1 and isname and si in (9,12): maxw=max(own,ACC_W if si==12 and 271<=sidx<=406 else NAME_W); lim=1      # item/card names (list columns)
            elif jl==1: maxw=max(own,SKILL_W if si in (18,21,24) else BAR_W); lim=1
            else: lim=jl; joined=BAR_W
            bar=not isname
        elif rel=='system.p' and si==27 and jl==1:
            bar=True; lim=1; maxw=max(own,TARGET_W) if 10<=sidx<=23 else BAR_W
        elif rel=='Note.p' and si==2 and jl==1: maxw=max(own,WORDS_W); lim=1         # Words list titles
        elif rel=='Note.p' and si==5 and jl==1 and sidx>=396: maxw=max(own,PROFILE_W); lim=1       # character profile fields
        lines=wrap(en,maxw)
        tot=sum(M.width(l) for l in lines)+M.width(' ')*(len(lines)-1)
        nch=sum(map(len,lines))+len(lines)-1
        if len(lines)>lim or (bar and nch>BAR_CH) or (joined and tot>joined) or (lim==1 and M.width(lines[0])>maxw):
            report.append(f'TOO LONG {sid}: {len(lines)}>{lim} lines or {tot}>{joined} joined :: {en}')
            OVER.append(dict(id=sid,jp=jp,en=en,maxw=maxw,lim=lim,joined=joined))
        ne=[]
        if rel=='system.p' and len(lines)>1: lines=[l+' ' for l in lines[:-1]]+lines[-1:]
        for li,line in enumerate(lines):
            if li: ne.append((1,2))
            pos=0
            for m in TOK.finditer(line):
                ne+=enc_plain(line[pos:m.start()],add,F,oldcell); pos=m.end()
                if m.group(1): ne.append((1,int(m.group(1))))
                elif m.group(2): ne.append((int(m.group(2)),int(m.group(3))))
                else:
                    h=int(m.group(4)); a,b,c,u,_=F['glyphs'][h]; ne.append((0,add(('old',h),oldcell(h),a,b,c,u)))
            ne+=enc_plain(line[pos:],add,F,oldcell)
        ne.append((1,0)); new_strs.append(ne)
    cells=(im['h']//21)*36
    texh=im['h']
    if len(newg)>cells:
        texh=-(-len(newg)//36)*21; cells=(texh//21)*36
        g=gim_resize(g,texh); lin,pal_a,im=gim_get(g)
    lin2=np.zeros_like(lin)
    for i,(cell,*_) in enumerate(newg):
        r,col=divmod(i,36); lin2[r*21:(r+1)*21,col*14:(col+1)*14]=best[cell]
    g2=gim_put(g,lin2,im)
    F2=fontdatf.build(F,[(a,b,c,u) for cell,a,b,c,u in newg],cells,texh)
    T2=fontstlb.build(T,new_strs)
    report.append(f'{rel}#{si}: {ntl}/{len(T["strs"])} translated, {len(newg)} glyphs, p95 {p95}px, maxlines {maxlines}')
    return {gi:g2,fi:F2,si:T2}
def enc_plain(s,add,F,oldcell):
    out=[]
    uni={u:i for i,(a,b,c,u,_) in enumerate(F['glyphs'])}
    for ch in s:
        if ord(ch)>=0x2000 and ord(ch) in uni:   # game symbol (♪ … ♡ etc.) – reuse original art
            h=uni[ord(ch)]; a,b,c,u,_=F['glyphs'][h]; out.append((0,add(('old',h),oldcell(h),a,b,c,u)))
        else:
            cell,a,b,c=M.g(ch); out.append((0,add(('en',ch),cell,a,b,c,ord(ch))))
    return out
def build_file(rel,ids,tm,report):
    x=open(f'{ROOT}/dec/{rel}','rb').read(); P=pack.Pack(x); repl={}
    for gi,fi,si in dump_script.groups(P): repl.update(process_group(rel,P,gi,fi,si,ids,tm,report))
    y=P.rebuild(repl)
    os.makedirs(os.path.dirname(f'{ROOT}/build/dec/{rel}'),exist_ok=True); open(f'{ROOT}/build/dec/{rel}','wb').write(y)
    raw=f'{ROOT}/raw/{rel}'; out=f'{ROOT}/build/files/{rel}'; os.makedirs(os.path.dirname(out),exist_ok=True)
    if open(raw,'rb').read(4)==b'OOCH':
        subprocess.run([OOCH,'c',f'{ROOT}/build/dec/{rel}',out,raw],check=True,capture_output=True)
    else: open(out,'wb').write(y)
    return out
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ids,tm=load_tl(); only=sys.argv[1:]
    files=sorted({i.split('#')[0] for i in ids}|({e['id'].split('#')[0] for e in json.load(open(ROOT+'/script_jp.json',encoding='utf-8')) if jkey(e['jp']) in tm}))
    if only: files=[f for f in files if f in only]
    report=[]
    for rel in files: build_file(rel,ids,tm,report); print('built',rel,flush=True)
    open(ROOT+'/build/insert_report.txt','w',encoding='utf-8').write('\n'.join(report))
    json.dump(OVER,open(ROOT+'/build/overflow.json','w',encoding='utf-8'),ensure_ascii=False,indent=0); print('\n'.join(report[-40:]))
