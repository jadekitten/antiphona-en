"""'pack' container: header ... u32 size[k], u32 offset[k+1] (last = file length), names..., entries aligned."""
import struct
class Pack:
    def __init__(s,d):
        assert d[:4]==b'pack'; s.d=bytearray(d); L=len(d)
        # locate offset table: u32 == L, walk backwards while monotone decreasing
        cands=[i for i in range(8,min(L,0x40000),4) if struct.unpack_from('<I',d,i)[0]==L]
        for e in cands:
            j=e; offs=[L]
            while j-4>=8:
                v=struct.unpack_from('<I',d,j-4)[0]
                if v>=offs[0] or v==0: break
                offs.insert(0,v); j-=4
            k=len(offs)-1
            if k<2: continue
            sz=list(struct.unpack_from(f'<{k}I',d,j-4*k))
            if all(0<=sz[i]<=offs[i+1]-offs[i] for i in range(k)):
                s.k=k; s.offs=offs; s.sizes=sz; s.off_pos=j; s.size_pos=j-4*k; break
        else: s._tolerant(d,L,cands)
        s.align=16
    def _tolerant(s,d,L,cands):
        # variant: empty entries have offset 0, and/or one padding word between size and offset tables
        for e in cands:
            j=e; offs=[L]; last=L
            while j-4>=8:
                v=struct.unpack_from('<I',d,j-4)[0]
                if v!=0 and v>=last: break
                offs.insert(0,v); j-=4
                if v: last=v
            while offs and offs[0]==0: offs.pop(0); j+=4
            k=len(offs)-1
            if k<2: continue
            def nxt(i):
                for o in offs[i+1:]:
                    if o: return o
            for gap in (0,4):
                sp=j-4*k-gap
                if sp<8: continue
                sz=list(struct.unpack_from(f'<{k}I',d,sp))
                if all((offs[i]==0 and sz[i]==0) or (offs[i] and 0<=sz[i]<=nxt(i)-offs[i]) for i in range(k)):
                    s.k=k; s.offs=offs; s.sizes=sz; s.off_pos=j; s.size_pos=sp; return
        raise ValueError('no offset table')
    def entry(s,i): return bytes(s.d[s.offs[i]:s.offs[i]+s.sizes[i]])
    def find(s,pos):
        for i in range(s.k):
            if s.offs[i]<=pos<s.offs[i+1]: return i
    def rebuild(s,repl):
        """repl: {index: bytes}. returns new file bytes"""
        out=bytearray(s.d[:s.offs[0]]); offs=[]; sizes=[]
        for i in range(s.k):
            if s.offs[i]==0 and i not in repl: offs.append(0); sizes.append(0); continue
            data=repl.get(i, s.entry(i))
            nx=next((o for o in s.offs[i+1:] if o),len(s.d))
            pad=s.d[s.offs[i]+s.sizes[i]:nx] if i not in repl else b''
            offs.append(len(out)); sizes.append(len(data)); out+=data
            if i in repl:
                while len(out)%s.align: out+=b'\0'
            else: out+=pad
                
        offs.append(len(out))
        struct.pack_into(f'<{s.k}I',out,s.size_pos,*sizes)
        struct.pack_into(f'<{s.k+1}I',out,s.off_pos,*offs)
        return bytes(out)
