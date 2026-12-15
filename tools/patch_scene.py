"""Proof-of-concept: put English into the opening scene of MAP/21/m_021.p (in place, same slot sizes)."""
import sys,struct,json,numpy as np
sys.path.insert(0,'H:/work/antiphona_tl/tools'); sys.stdout.reconfigure(encoding='utf-8')
import gim, en_font
ROOT='H:/work/antiphona_tl'
SRC=ROOT+'/dec/MAP/21/m_021.p'; OUT=ROOT+'/build/m_021.p.dec'
GIM_OFF=0x5f560
SPECIAL={'♪':11,'…':6}
TL={
0xb10cc:"Singing here again, huh?",
0xb1100:"Campanella! You came!",
0xb1140:"We're neighbors! What do you mean?",
0xb1188:"I can't help it!\nI'm just happy!",
0xb11d8:"Your singing AND your\nflattery got better.",
0xb1238:"Hehe, thanks.",
0xb125c:"Come on, it's almost time,\nright? Everyone's waiting.",
0xb12d0:"Oh, yeah. Right.",
0xb12fc:"Say, Campanella...",
0xb1328:"There's something I\nhave to tell you...",
0xb1384:"I'll be a mom next spring.",
0xb13c0:"Huh... Wait, WHAT?!",
0xb13f4:"Even Rion doesn't know yet♪",
0xb1434:"Honestly, girl...\nSome Songstress you are.",
}
def tokens(line):
    out=[]; buf=''
    for ch in line:
        if ch in SPECIAL:
            if buf: out+= [buf[i:i+2].ljust(2) for i in range(0,len(buf),2)]; buf=''
            out.append(ch)
        else: buf+=ch
    if buf: out+= [buf[i:i+2].ljust(2) for i in range(0,len(buf),2)]
    return out
def slot_len(d,off):
    n=0
    while True:
        lo,hi=struct.unpack_from('<HH',d,off+4*n); n+=1
        if lo==1 and hi==0: return n
d=bytearray(open(SRC,'rb').read())
# collect tokens
enc={}; pairs=[]
for off,t in TL.items():
    toks=[]
    for li,line in enumerate(t.split('\n')):
        if li: toks.append('\n')
        toks+=tokens(line)
    enc[off]=toks
    for k in toks:
        if len(k)==2 and k not in pairs: pairs.append(k)
# allocate cells from the top of the kanji block downward
free=list(range(816,816-len(pairs),-1))
cellof=dict(zip(pairs,free))
print('pairs',len(pairs),'cells',free[-1],'..',free[0])
# write strings
for off,toks in enc.items():
    n=slot_len(d,off); ents=[]
    for k in toks:
        if k=='\n': ents.append((1,2))
        elif k in SPECIAL: ents.append((0,SPECIAL[k]))
        else: ents.append((0,cellof[k]))
    if len(ents)+1>n: raise SystemExit(f'{off:#x} too long: {len(ents)+1}>{n}  {TL[off]!r}')
    ents+= [(0,0)]*(n-1-len(ents)) + [(1,0)]
    for i,(lo,hi) in enumerate(ents): struct.pack_into('<HH',d,off+4*i,lo,hi)
    print(f'{off:#x} {len(toks)+1:2d}/{n:2d} {TL[off]!r}')
# draw glyphs into the GIM (8bpp swizzled, palette = white alpha ramp)
g=bytes(d[GIM_OFF:]); blocks,img=gim.parse(g); im=img(blocks[4][0]); pl=img(blocks[5][0])
pal_a=np.array([g[pl['data']+4*i+3] for i in range(256)],np.int32)
W,H=im['w'],im['h']; stride=W; hh=((H+7)//8)*8
raw=g[im['data']:im['data']+stride*hh]
lin=np.frombuffer(gim._unswizzle(raw,stride,hh),np.uint8).reshape(hh,stride).copy()
# alpha value -> best palette index
best=np.array([int(np.argmin(np.abs(pal_a-a))) for a in range(256)],np.uint8)
for k,c in cellof.items():
    r,col=divmod(c,36); a=(en_font.render_pair(k[0],k[1])*255).round().astype(np.int32)
    lin[r*21:(r+1)*21, col*14:(col+1)*14]=best[a]
def swizzle(lin):
    out=bytearray(); bw=stride//16
    for by in range(hh//8):
        for bx in range(bw):
            for y in range(8): out+=lin[by*8+y, bx*16:bx*16+16].tobytes()
    return bytes(out)
sw=swizzle(lin); assert len(sw)==len(raw)
d[GIM_OFF+im['data']:GIM_OFF+im['data']+len(sw)]=sw
import os; os.makedirs(ROOT+'/build',exist_ok=True); open(OUT,'wb').write(d); print('wrote',OUT)
