import sys,re
from pathlib import Path
from struct import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
import romio
from helpers import headers
from yaz import encode
romio.DMA_OFFSET=0x1a8d0
ROOT=Path(sys.argv[1])if len(sys.argv)>1 else Path.cwd()
# Private recording fixtures only: delivered ROM retains all original player spawns.
for name,ss,pos,room,yaw in [('mountain',1438,(-225,-25,740),0,10000),('grave',1374,(125,24,435),0,23040),('town',1531,(1015,100,-575),0,23040),('astro',1319,(-95,-84,-145),1,10000),('bar',1194,(-55,-8,120),0,23040),('corridor',1319,(60,-480,875),0,23040)]:
 r=romio.Rom((ROOT/'test.z64').read_bytes());d=bytearray(r.read(ss))
 for off,op,n,ptr in headers(d,2):
  if op==6:
   for j in range(3 if ss==1319 else 1):d[(ptr&0xffffff)+j*2+1]=room
  if op==0:
   for j in range(n):
    at=(ptr&0xffffff)+j*16;pack_into('>3h',d,at+2,*pos);pack_into('>h',d,at+10,yaw);pack_into('>H',d,at+14,0xbff)
 old=r.entries[ss];enc=encode(bytes(d));enc=enc.ljust((len(enc)+15)&~15,b'\0');others=sorted((e[2],e[3]or e[2]+e[1]-e[0])for i,e in enumerate(r.entries)if i!=ss and e[2]not in(0,0xffffffff));end=next(a for a,b in others if a>old[2]);at=old[2]
 if at+len(enc)>end:raise Exception('fixture capacity',ss,len(enc),end-at)
 r.data[at:at+len(enc)]=enc;r.entries[ss]=(*old[:2],at,at+len(enc));pack_into('>4I',r.data,romio.DMA_OFFSET+ss*16,*r.entries[ss]);romio.repair_checksum(r.data);(ROOT/(name+'.z64')).write_bytes(r.data)
 print(name,pos)
