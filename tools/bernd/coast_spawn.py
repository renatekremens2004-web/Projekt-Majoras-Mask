import sys
from pathlib import Path
from struct import *
sys.path[:0]=['/workspace/Fortschritt-DEBUG','/workspace/scratch/dritter-bruder','/tmp/bernd']
import romio
from build68 import headers
from yaz import encode
romio.DMA_OFFSET=0x1a8d0
r=romio.Rom(Path('/tmp/bernd/test.z64').read_bytes());slot=1351;d=bytearray(r.read(slot))
for off,op,n,ptr in headers(d,2):
 if op!=0:continue
 start=ptr&0xffffff
 for i in range(n):
  pack_into('>3h',d,start+i*16+2,1200,80,4480);pack_into('>h',d,start+i*16+10,-32768)
e=r.entries[slot];raw=encode(bytes(d));raw=raw.ljust((len(raw)+15)&~15,b'\0');end=next(a[2]for a in sorted(r.entries,key=lambda a:a[2])if a[2]>e[2]);assert e[2]+len(raw)<=end
r.data[e[2]:e[2]+len(raw)]=raw;r.entries[slot]=(e[0],e[1],e[2],e[2]+len(raw));pack_into('>4I',r.data,romio.DMA_OFFSET+slot*16,*r.entries[slot]);romio.repair_checksum(r.data);Path('/tmp/bernd/coast-spawn.z64').write_bytes(r.data)
print('Prepared native coastal player spawn; test ROM only.')
