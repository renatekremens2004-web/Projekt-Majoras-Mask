"""Private test start in the real arena. Never applied to the production ROM."""
from pathlib import Path
from struct import unpack_from as u,pack_into
import sys
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/p)for p in('layton','brundle-labor')]
from build_native import Builder,headers,write_scene,romio
from reader import place
src,dst,variant=sys.argv[1:];variant=int(variant)
sc,room,pos=[(0x21,6,(-660,600,0)),(0x21,12,(660,1800,0)),(0x1d,5,(950,-1370,-950)),(0x18,4,(-1230,780,-990)),(0x60,3,(-1088,0,-196))][variant]
b=Builder(Path(src).read_bytes());vr=u('>2I',b.code,0x11e980+sc*16);ss=next(n for n,e in enumerate(b.r.entries)if e[:2]==vr);s=bytearray(b.r.read(ss))
for at,op,n,ptr in headers(s,2):
 p=ptr&0xffffff
 if op==0:
  for j in range(n):pack_into('>3h',s,p+16*j+2,*pos);pack_into('>h',s,p+16*j+10,-16384);pack_into('>H',s,p+16*j+14,0xdff)
 if op==6:s[p]=0;s[p+1]=room
# Existing laboratory entrance is a simple, already verified PAL entrance group.
ptr=u('>I',b.code,0x120400+8*12+4)[0]-0x800a5fe0;entry=u('>I',b.code,ptr)[0]-0x800a5fe0;pack_into('>BBH',b.code,entry,sc,0,0x0102)
write_scene(b,sc,place(b,ss,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);Path(dst).write_bytes(b.r.data)
