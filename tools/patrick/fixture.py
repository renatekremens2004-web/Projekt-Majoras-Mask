import sys
from pathlib import Path
from struct import unpack_from as u,pack_into
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,headers,write_scene,romio
from reader import place
src,dst,sid,room,x,y,z=sys.argv[1:];sid=int(sid,0);room=int(room);b=Builder(Path(src).read_bytes());v=u('>2I',b.code,0x11e980+sid*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss))
for at,op,n,ptr in headers(s,2):
 p=ptr&0xffffff
 if op==0:
  for j in range(n):pack_into('>3h',s,p+16*j+2,*map(int,[x,y,z]));pack_into('>h',s,p+16*j+10,-32768);pack_into('>H',s,p+16*j+14,0x2ff if sid==0x38 else 0xdff)
 if op==6:
  s[p]=0;s[p+1]=room
write_scene(b,sid,place(b,ss,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);Path(dst).write_bytes(b.r.data)
