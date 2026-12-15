import struct, re, sys, os
odi,dat,out=sys.argv[1:4]
d=open(odi,'rb').read()
pat=re.compile(rb'[A-Za-z0-9_\-]+(\.[A-Za-z0-9]{1,4})?\x00')
p=0xb4; cur=''; ents=[]
while p+40<=len(d):
    name=d[p:p+32]; m=pat.match(name)
    if m and all(b==0 for b in name[m.end():]):
        n=name[:m.end()-1].decode(); off,size=struct.unpack('<II',d[p+32:p+40])
        if '.' not in n:
            cur = ('MAP/'+n) if (cur.startswith('MAP') and n.isdigit()) else n
        else: ents.append((p,(cur+'/' if cur else '')+n,off,size))
        p+=40
    else: p+=4
f=open(dat,'rb')
with open(os.path.join(out,'manifest.tsv'),'w') as mf:
    for p,n,off,size in ents:
        mf.write(f"{p}\t{n}\t{off}\t{size}\n")
        dst=os.path.join(out,'raw',n); os.makedirs(os.path.dirname(dst),exist_ok=True)
        f.seek(off); open(dst,'wb').write(f.read(size))
print(len(ents))
