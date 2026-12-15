"""Copy the original ISO and apply every file in build/files (and build/media) to VOL1.DAT/VOL1.odi.
Files that grew are appended at the end of VOL1.DAT; the ISO directory record and volume size are updated."""
import os,sys,struct,shutil
ROOT='H:/work/antiphona_tl'
SRC='H:/work/Antiphona no Seikahime - Tenshi no Score Op.A (Japan) (v1.01).iso'
DST=ROOT+'/build/Antiphona_EN.iso'
ODI_LBA,DAT_LBA,DAT_SIZE0=56800,57008,651112896
def iso_find(iso,path):
    """Return (record offset, lba, size) of an ISO9660 file such as 'PSP_GAME/ICON0.PNG'."""
    iso.seek(16*2048+156); root=iso.read(34)
    lba,size=struct.unpack_from('<I',root,2)[0],struct.unpack_from('<I',root,10)[0]
    parts=path.upper().split('/')
    for n,part in enumerate(parts):
        iso.seek(lba*2048); data=iso.read(size); o=0; found=None
        while o<len(data):
            ln=data[o]
            if ln==0: o=(o//2048+1)*2048; continue
            nm=data[o+33:o+33+data[o+32]].decode('ascii','replace').split(';')[0]
            if nm==part: found=(lba*2048+o,struct.unpack_from('<I',data,o+2)[0],struct.unpack_from('<I',data,o+10)[0]); break
            o+=ln
        assert found,path
        rec,lba,size=found
    return found
def put_sysfiles(iso):
    """build/sys/<path> replaces PSP_GAME/<path> in place (must fit the old sectors)."""
    b=ROOT+'/build/sys'
    if not os.path.isdir(b): return
    for dp,dn,fn in sorted(os.walk(b)):
        for f in sorted(fn):
            if f.lower().endswith(('_preview.png','.h264')) or f.startswith('icon1_'): continue
            rel=os.path.relpath(os.path.join(dp,f),b).replace('\\','/')
            data=open(os.path.join(dp,f),'rb').read(); rec,lba,size=iso_find(iso,'PSP_GAME/'+rel)
            assert (len(data)+2047)//2048<=(size+2047)//2048,(rel,len(data),size)
            iso.seek(lba*2048); iso.write(data+b'\0'*(((size+2047)//2048)*2048-len(data)))
            iso.seek(rec+10); iso.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
            print('  PSP_GAME/'+rel,len(data),'bytes')
def main(dst=DST):
    # VOL1.odi lists some files twice under the same name (identical copies); patch every entry.
    rows={}
    for r in (l.rstrip('\n').split('\t') for l in open(ROOT+'/manifest.tsv',encoding='utf-8')):
        rows.setdefault(r[1],[]).append((int(r[0]),int(r[2]),int(r[3])))
    files={}
    for base in ('files','media'):
        b=f'{ROOT}/build/{base}'
        for r,ds,fs in os.walk(b):
            for f in fs:
                rel=os.path.relpath(os.path.join(r,f),b).replace('\\','/'); files[rel]=os.path.join(r,f)
    print('copying ISO...',flush=True); shutil.copyfile(SRC,dst)
    end=DAT_SIZE0; moved=0
    with open(dst,'r+b') as iso:
        for rel,p in sorted(files.items()):
            data=open(p,'rb').read(); reloc=None
            for ent,off,size in rows[rel]:
                if len(data)<=size: newoff=off; pad=size-len(data)
                else:
                    if reloc is None:
                        end=(end+15)//16*16; reloc=end; end+=len(data); moved+=1
                        iso.seek(DAT_LBA*2048+reloc); iso.write(data)
                    newoff=reloc; pad=None
                if pad is not None: iso.seek(DAT_LBA*2048+newoff); iso.write(data+b'\0'*pad)
                iso.seek(ODI_LBA*2048+ent+32); iso.write(struct.pack('<II',newoff,len(data)))
        # grow DAT + ISO
        sectors=(end+2047)//2048; total=DAT_LBA+sectors
        total=max(total,374944)
        iso.seek(total*2048-1); iso.write(b'\0') if iso.seek(0,2)<total*2048 else None
        iso.truncate(total*2048)
        # directory record of VOL1.DAT
        pat=struct.pack('<I',DAT_LBA)+struct.pack('>I',DAT_LBA)
        iso.seek(0); head=iso.read(DAT_LBA*2048 if DAT_LBA*2048<64<<20 else 64<<20)
        i=head.find(pat); assert i>0
        rec=i-2; assert head[rec+10:rec+18]==struct.pack('<I',DAT_SIZE0)+struct.pack('>I',DAT_SIZE0)
        iso.seek(rec+10); iso.write(struct.pack('<I',end)+struct.pack('>I',end))
        iso.seek(16*2048+80); iso.write(struct.pack('<I',total)+struct.pack('>I',total))
        put_sysfiles(iso)
    print(f'applied {len(files)} files ({moved} relocated), DAT {end} bytes, ISO {total} sectors -> {dst}')
if __name__=='__main__': main(*sys.argv[1:])
