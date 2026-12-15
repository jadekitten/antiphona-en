import sys
from capstone import *
d=open('H:/work/antiphona_tl/ram_08800000.bin','rb').read(); B=0x08800000
md=Cs(CS_ARCH_MIPS, CS_MODE_MIPS32+CS_MODE_LITTLE_ENDIAN); md.skipdata=True
a=int(sys.argv[1],16); n=int(sys.argv[2])
for ins in md.disasm(d[a-B:a-B+n*4],a): print(f"{ins.address:08x}: {ins.mnemonic} {ins.op_str}")
