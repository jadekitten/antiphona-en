"""English PARAM.SFO: TITLE = English title + patch version (shown in PPSSPP's title bar and game list)."""
import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__)); from version import VERSION,TITLE_EN
ROOT='H:/work/antiphona_tl'
def main():
    d=bytearray(open(f'{ROOT}/iso/PSP_GAME/PARAM.SFO','rb').read())
    mg,ver,kt,dt,n=struct.unpack('<4sIIII',d[:20])
    for i in range(n):
        e=20+16*i; ko,fmt,ln,mx,do=struct.unpack('<HHIII',d[e:e+16])
        k=d[kt+ko:d.index(b'\0',kt+ko)].decode()
        if k=='TITLE':
            t=f'{TITLE_EN} (English v{VERSION})'.encode()+b'\0'; assert len(t)<=mx,len(t)
            d[dt+do:dt+do+mx]=t+b'\0'*(mx-len(t)); d[e+4:e+8]=struct.pack('<I',len(t))
    os.makedirs(f'{ROOT}/build/sys',exist_ok=True); open(f'{ROOT}/build/sys/PARAM.SFO','wb').write(d); print('title:',t[:-1].decode())
if __name__=='__main__': main()
