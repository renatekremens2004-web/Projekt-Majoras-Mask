from pathlib import Path
from struct import *
import sys
sys.path.insert(0,'/workspace/Fortschritt-DEBUG')
import romio
romio.DMA_OFFSET=0x1a8d0
root=Path('/tmp/luigi-cap')
r=romio.Rom(Path('/tmp/business-fish/notebook.z64').read_bytes());c=bytearray(r.read(49))
d=bytearray(r.read(167));end=len(d)-unpack_from('>I',d,len(d)-4)[0]
footer=bytearray(d[end:])
elf=(root/'draw.o').read_bytes();off=unpack_from('>I',elf,32)[0]
sh=[unpack_from('>10I',elf,off+i*40) for i in range(unpack_from('>H',elf,48)[0])]
s=sh[unpack_from('>H',elf,50)[0]];names=elf[s[4]:s[4]+s[5]]
h=next(h for h in sh if names[h[0]:].split(b'\0')[0]==b'.text');text=elf[h[4]:h[4]+h[5]]
payload=bytearray(144);text_offset=end+144;payload.extend(text)
payload.extend(bytes(-(end+len(payload))%16));mesh_offset=end+len(payload);payload.extend((root/'mesh.bin').read_bytes())
payload.extend(bytes(-(end+len(payload))%16));info_offset=end+len(payload);payload.extend((root/'info.bin').read_bytes())
words=[
 0x27bdffc0,0xafbf003c,0xafa40028,0xafa5002c,0xafa60030,0xafa70034,
 0x8fa80050,0xafa80010,
 0x04110001,0,
]
pc=end+40
delta=0x35dc-pc
words += [0x27f90000|(delta&65535),0x0320f809,0,0x8fa40028,0x8fa5002c,0x04110001,0]
pc2=end+17*4
words += [0x27e60000|((mesh_offset-pc2)&65535),0x27e70000|((info_offset-pc2)&65535)]
loc=end+len(words)*4
words += [0x04110000|((text_offset-loc-4)//4&65535),0,0x8fbf003c,0x03e00008,0x27bd0040]
assert len(words)*4<=144
for i,w in enumerate(words):pack_into('>I',payload,i*4,w)
addr=0x809329d0+end
# Redirect only Gorman's post-limb callback. Its original logic runs first.
for at,expected,new in [(0x38f8,0x3c0c8093,0x3c0c0000|((addr+32768)>>16)),(0x3904,0x258c5fac,0x258c0000|(addr&65535))]:
 assert unpack_from('>I',d,at)[0]==expected,(hex(at),hex(unpack_from('>I',d,at)[0]))
 pack_into('>I',d,at,new)
pack_into('>I',footer,8,unpack_from('>I',footer,8)[0]+len(payload))
(root/'actor-cap.bin').write_bytes(d[:end]+payload+footer)
print('extra cap memory',len(payload),'callback',hex(addr),'mesh',hex(mesh_offset))
