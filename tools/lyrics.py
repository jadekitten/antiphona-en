"""Replace the sung-lyric caption sheets (24px rows, centred at x=240, quads 480px wide) with English.
Every GIM picture in d_/*.p whose decoded pixels hash to a known sheet is patched (music-room copies too)."""
import sys,os,glob,hashlib,subprocess,struct,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
import gim,dxt
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT='H:/work/antiphona_tl'; OOCH=ROOT+'/tools/c/ooch.exe'
FONT='C:/Windows/Fonts/LiberationSansNarrow-Bold.ttf'
SHEETS={
'3660d159':{0:"Open the window, stand by",1:"Look, the camera's starting to roll",2:"Every day, everyone's the star"},
'27fef736':{0:"I'm sure I've been waiting all along",1:"At last, for sure, it's coming true",2:"My heart's astir, it's destiny",
 3:"Hold me tight, make my heart skip, romance me",4:"Someday, for sure, I'll make it mine",5:"I am a girl, and I'm a hero of justice!"},
'c372e66b':{0:"Sow the seeds of happiness in your heart",1:"I watch your back as you set off",2:"If ever the rain of tears won't stop falling",
 3:"Close your eyes and listen closely",4:"From here, let us pray",5:"Let us sing of tomorrow",6:"So we won't lose our way in yesterday",
 7:"Rain, then starry skies, drops of dreams",8:"May your wishes come true"},
'c0c9ab77':{0:"This wondrous beauty, this supreme figure",1:"Captivating the whole world, lovely Marjoly",2:"My overflowing charm, I'll share it with you",
 3:"The guiding goddess of troubled maidens",4:"Founder of the Majorigal Cult",5:"My name is Marjoly",
 6:"What matters is (guts and) your heart's (attitude)",7:"Rise up, maidens (seekers of beauty)",8:"I shall grant you the magic mirror",
 9:"(Your dreams) seek, (the spell) chant, (and) sing",10:"Ahh, Majorigirl la Majorigal~",11:"Mirror, mirror, enchant all pure maidens",
 12:"No arguments! Thrills, a racing heart, a beat that won't stop",13:"Mirror, mirror, just chant it",14:"And the ideal you picture comes true",
 15:"Be greedy for dreams and for love",16:"To all who swear they'll get everything they desire",17:"The magical Beauty Mirror",
 18:"Song, ring out! Seize your wishes!",19:"I am the goddess of beauty, Marjoly!"},
'ecf0fb7b':{0:"More eloquent than a billion words (so eloquent)",1:"(so eloquent)",2:"Eyes speak of destiny (more than words can tell)",
 3:"(more than words can tell)",4:"A miracle that makes even love pale (a divine miracle)",5:"Ah, too fleeting to call it love",
 6:"How sad (how sad)",7:"Bid farewell to the past (find your courage)",
 8:"Give in to a sweet dream once more (believe in this miracle)",9:"I can't hold back!! A supreme romance that can never be",
 10:"Classy pickup lines can wait",11:"Let's dig in! (Let's dig in!?)",12:"Just a fling? Then you're warmly welcome (welcome~!?)",
 13:"Wine and feasting every night",14:"Much ado all night long",15:"This wild and rowdy road",16:"of my love, ah, may it be blessed"},
'6ba4948e':{0:"What on earth could this be?",1:"Such a strange feel. Fluffy cotton candy? No...",2:"Then it's yours. It must be your feather",
 3:"...So that means you're an angel?",4:"An angel? Where?! Was that song just now magic?",5:"A confession? I can't eat that! Sing instead!",
 6:"Words of love float away, hiding in the clouds?",7:"O misheard song that saves the world",8:"With a misheard song, anything can be solved",
 9:"Softly, gently",10:"Play dumb and nod along. I see!",11:"Let's go! About face! Blindfold on, pretend you can't hear?",
 12:"Head in the clouds? A sun shower!",13:"Off the mark? Bull's-eye!",14:"Onward, Misheard Operetta!",
 15:"\"I'm lost. What do I do?\"",16:"\"I can't sing well. Why not?\"",17:"\"I know!\"    \"But...\"    \"Let's sing!\"",
 18:"\"Who are you?\"    \"What's that song?\"",19:"\"Huh, a song?\"    \"Yes, a song!\"",20:"\"How can you sing?!\""},
'75f5d260':{0:"Sparkling, teardrops become stars of wishes",1:"Swaying, I play a melody of dreams",2:"Our wishes join and become a bell of hope",
 3:"Believing we'll meet again someday, let's step forward",4:"Holding a small miracle close to my heart",
 5:"Surely to you, to tomorrow, I can fly",6:"The tones we layered are the heartbeat of courage",
 7:"Let's ring out our dreams and send our hearts past this sky"},
'615303b6':{1:"Where should I go home to? Alone in the dark, I wander",2:"Deep within a dream, the sound that unlocks the heart's maze",
 3:"Echoing through the valley, secrets flutter down",4:"Ne leza la zaai a, O flower of fate",5:"Laraai ya nanaai ya, my very life!",
 6:"You are my everything, from beyond that dream",7:"Take me away",8:"Tell me, is this dark scent my heart, without even a color?",
 9:"Come, open up. I'll hold you, loneliness and all",10:"Tell me, where did I come from? This world I see is an illusion",
 11:"I'll fly away, see, anywhere. Play, sonata, and guide me"},
}
def render_rows(base,rows):
    """base: RGBA uint8 (h,512,4). Clear and redraw the given rows."""
    S=4; out=base.copy(); h=base.shape[0]
    for r,t in rows.items():
        y0=r*24; out[y0:y0+24]=0
        sz=18
        while True:
            f=ImageFont.truetype(FONT,sz*S)
            L=Image.new('L',(512*S,24*S),0); d=ImageDraw.Draw(L)
            if d.textlength(t,font=f)<=468*S or sz<=12: break
            sz-=1
        d.text((240*S,12*S),t,font=f,fill=255,anchor='mm')
        O=L.filter(ImageFilter.MaxFilter(2*S+1)).filter(ImageFilter.GaussianBlur(S*0.6))
        F=np.asarray(L.resize((512,24),Image.LANCZOS),np.float32)/255
        Ol=np.asarray(O.resize((512,24),Image.LANCZOS),np.float32)/255
        a=np.clip(np.maximum(F,Ol*0.95),0,1)
        rgb=np.where(a>0,F/np.maximum(a,1e-6),0)*255
        blk=out[y0:y0+24]
        blk[...,:3]=np.clip(rgb,0,255)[...,None].astype(np.uint8); blk[...,3]=(a*255).astype(np.uint8)
    return out
def swizzle(lin,stride,hh):
    out=bytearray()
    for by in range(hh//8):
        for bx in range(stride//16):
            for y in range(8): out+=lin[(by*8+y)*stride+bx*16:(by*8+y)*stride+bx*16+16]
    return bytes(out)
def encode_into(g,im,palimg,rgba):
    g=bytearray(g); w,h=im['w'],im['h']
    if im['fmt']==10:
        g[im['data']:im['data']+w*h]=dxt.encode(rgba); return bytes(g)
    pal=np.array(gim._decode_pixels(palimg['fmt'],bytes(g[palimg['data']:palimg['end']]),palimg['w'],1),np.int32)
    def pm(c): c=c.astype(np.int32); return np.concatenate([c[...,:3]*c[...,3:4]//255,c[...,3:4]],-1)
    px=pm(rgba.reshape(-1,4)); pal=pm(pal)
    wts=np.array([1,1,1,1])
    idx=np.empty(len(px),np.uint8)
    for i in range(0,len(px),8192):
        dd=(((px[i:i+8192,None,:]-pal[None,:,:])**2)*wts).sum(2); idx[i:i+8192]=dd.argmin(1)
    idx=idx.reshape(h,w)
    bpp={4:4,5:8}[im['fmt']]; stride_px=((w*bpp+127)//128)*128//bpp; stride=stride_px*bpp//8; hh=((h+7)//8)*8
    full=np.zeros((hh,stride_px),np.uint8); full[:h,:w]=idx
    if bpp==4: lin=(full[:,0::2]|(full[:,1::2]<<4)).astype(np.uint8).tobytes()
    else: lin=full.tobytes()
    data=swizzle(lin,stride,hh) if im['order']==1 else lin
    g[im['data']:im['data']+len(data)]=data; return bytes(g)
def main():
    os.makedirs(ROOT+'/build/lyr',exist_ok=True); done={}
    for src in sorted(glob.glob(ROOT+'/dec/d_/*.p')):
        rel=os.path.relpath(src,ROOT+'/dec').replace('\\','/')
        cur=f'{ROOT}/build/dec/{rel}'; x=bytearray(open(cur if os.path.exists(cur) else src,'rb').read())
        orig=open(src,'rb').read(); changed=False
        i=orig.find(b'MIG.00.1PSP')
        while i>=0:
            try: ims=gim.to_images(orig[i:])
            except Exception: ims=[]
            if ims:
                blocks,img=gim.parse(orig[i:]); pals=blocks.get(5,[])
                for k,(I,im) in enumerate(ims):
                    A=np.asarray(I.convert('RGBA'))
                    hsh=hashlib.md5(np.asarray(I).tobytes()).hexdigest()[:8]
                    if hsh not in SHEETS: continue
                    new=render_rows(A,SHEETS[hsh])
                    g=bytes(x[i:])
                    palimg=img(pals[min(k,len(pals)-1)]) if pals else None
                    g2=encode_into(g,im,palimg,new)
                    x[i:i+len(g2)]=g2; changed=True; done.setdefault(hsh,[]).append(rel)
                    if hsh not in [os.path.basename(p)[:8] for p in glob.glob(ROOT+'/build/lyr/*_en.png')]:
                        bg=Image.new('RGBA',(new.shape[1],new.shape[0]),(30,30,50,255)); bg.alpha_composite(Image.fromarray(new)); bg.convert('RGB').save(f'{ROOT}/build/lyr/{hsh}_en.png')
            i=orig.find(b'MIG.00.1PSP',i+16)
        if changed:
            os.makedirs(os.path.dirname(cur),exist_ok=True); open(cur,'wb').write(x)
            raw=f'{ROOT}/raw/{rel}'; out=f'{ROOT}/build/files/{rel}'; os.makedirs(os.path.dirname(out),exist_ok=True)
            if open(raw,'rb').read(4)==b'OOCH': subprocess.run([OOCH,'c',cur,out,raw],check=True,capture_output=True)
            else: open(out,'wb').write(bytes(x))
            print('patched',rel,flush=True)
    for h in SHEETS: print(h,done.get(h,'NOT FOUND'))
if __name__=='__main__': main()
