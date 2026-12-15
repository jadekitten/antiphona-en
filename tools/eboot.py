"""Translate the UTF-8 strings in the main program (save-screen texts, chapter titles, place names).
Needs raw/sys/EBOOT_dec.BIN: the decrypted EBOOT, dumped by PPSSPP (DumpFileTypes = 1 in ppsspp.ini ->
memstick/PSP/SYSTEM/DUMP/ULJS00229_EBOOT.BIN). Strings are replaced in place (English UTF-8 is shorter),
NUL-padded. Output build/sys/SYSDIR/EBOOT.BIN (unencrypted ELF; PPSSPP and custom firmware run it)."""
import json,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from jkey import jkey
ROOT='H:/work/antiphona_tl'
def main():
    b=bytearray(open(f'{ROOT}/raw/sys/EBOOT_dec.BIN','rb').read())
    T=json.load(open(f'{ROOT}/tl/sys/eboot.json',encoding='utf-8'))
    for t in T:
        o,n=t['off'],t['len']; assert jkey(b[o:o+n].decode())==t['jp_key'] and b[o+n]==0,hex(o)
        e=t['en'].encode(); assert len(e)<=n,(t['en'],len(e),n)
        b[o:o+n]=e+b'\0'*(n-len(e))
    os.makedirs(f'{ROOT}/build/sys/SYSDIR',exist_ok=True); open(f'{ROOT}/build/sys/SYSDIR/EBOOT.BIN','wb').write(b)
    print('EBOOT strings',len(T))
if __name__=='__main__': main()
