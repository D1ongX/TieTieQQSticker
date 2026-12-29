from capstone import *
from pathlib import Path
import sys, struct
import lief
m=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
name=sys.argv[1] if len(sys.argv)>1 else 'TieTieTrial'
b=lief.MachO.parse(name).at(0);d=Path(name).read_bytes();base=0x100000000
for sym in b.symbols:
 if 'IVAR' in sym.name or 'LocalLibrary' in sym.name: print(hex(sym.value-base),sym.name, d[sym.value-base:sym.value-base+8].hex())
for sec in b.sections:
 if sec.name=='__objc_classlist':
  for i in range(sec.offset,sec.offset+sec.size,8):
   cls=struct.unpack_from('<Q',d,i)[0]-base;ptr=struct.unpack_from('<Q',d,cls+32)[0]-base;print('class offset, RO, flags, start, size',hex(cls),hex(ptr),struct.unpack_from('<III',d,ptr))
if name=='TieTieTrial':
 for x in m.disasm(d[0x2cd0:0x2d84],0x2cd0): print(hex(x.address),x.mnemonic,x.op_str)
