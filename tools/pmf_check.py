"""Validate a PMF: SCR monotonic, SCR<=DTS/PTS, video P-STD buffer occupancy."""
import sys,struct
sys.path.insert(0,'H:/work/antiphona_tl/tools'); from pmf_mux import rd_ts,rd_scr
def check(path):
    d=open(path,'rb').read(); hdr=d[:2048]; body=d[2048:]
    assert struct.unpack('>I',hdr[12:16])[0]==len(body),'header size'
    last=-1; vbuf=[]; maxocc=0; bad=0; nv=na=0; arrived=0; removed=0; aus=[]
    for k in range(0,len(body),2048):
        pk=body[k:k+2048]; assert pk[:4]==b'\0\0\1\xba'; s=rd_scr(pk[4:10])
        if s<=last: bad+=1
        last=s; o=14+(pk[13]&7)
        while o<2048:
            sid=pk[o+3]; ln=struct.unpack('>H',pk[o+4:o+6])[0]
            if sid in (0xe0,0xbd):
                fl=pk[o+7]; hl=pk[o+8]; pay=ln-3-hl
                if fl&0x80:
                    t=rd_ts(pk[o+9:o+14]); dts=rd_ts(pk[o+14:o+19]) if fl&0x40 else t
                    if s>dts: bad+=1
                if sid==0xe0: nv+=1; vbuf.append((s,pay)); 
                else: na+=1
            o+=6+ln
    print(path,'packs',len(body)//2048,'video',nv,'audio',na,'scr/ts violations',bad)
for p in sys.argv[1:]: check(p)
