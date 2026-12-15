import struct, re, sys, collections
d=open(sys.argv[1],'rb').read()
pat=re.compile(rb'[A-Za-z0-9_\-]+(\.[A-Za-z0-9]{1,4})?\x00')
ents=[];p=0xb4
while p+40<=len(d):
    name=d[p:p+32]
    m=pat.match(name)
    if m and all(b==0 for b in name[m.end():]):
        off,size=struct.unpack('<II',d[p+32:p+40])
        ents.append((p,name[:m.end()-1].decode(),off,size)); p+=40
    else: p+=4
print(len(ents))
files=[e for e in ents if '.' in e[1]]
dirs=[e for e in ents if '.' not in e[1]]
print('files',len(files),'dirs',len(dirs))
for e in dirs: print('DIR',hex(e[0]),e[1],e[2],e[3])
ext=collections.Counter(e[1].rsplit('.',1)[1] for e in files); print(ext)
tot=sum(e[3] for e in files); print('total',tot)
with open(sys.argv[2],'w') as f:
    for e in files: f.write(f"{e[0]:x}\t{e[1]}\t{e[2]}\t{e[3]}\n")
