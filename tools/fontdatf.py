"""FONTDATF: header 0x38 bytes, then per glyph 16 bytes: i32 a (left), i32 b (ink width), i32 c (right), u16 unicode, u16 index."""
import struct
HDR='<8sIHHII'+'H'*14
def parse(d):
    assert d[:8]==b'FONTDATF'
    n,cells=struct.unpack_from('<II',d,0x10)
    h=list(struct.unpack_from('<14H',d,0x18))
    g=[struct.unpack_from('<iiiHH',d,0x38+16*i) for i in range(n)]
    return dict(n=n,cells=cells,h=h,glyphs=g,head=d[:0x38])
def build(f,glyphs,cells,tex_h):
    head=bytearray(f['head']); h=list(f['h'])
    h[2]=tex_h; h[4]=tex_h; h[6]=tex_h//21
    struct.pack_into('<II',head,0x10,len(glyphs),cells); struct.pack_into('<14H',head,0x18,*h)
    out=bytearray(head)
    for i,(a,b,c,u) in enumerate(glyphs): out+=struct.pack('<iiiHH',a,b,c,u,i)
    return bytes(out)
