"""Isolated validation fixtures; these scene shortcuts never enter production."""
from pathlib import Path
from struct import unpack_from as u,pack_into
import sys
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,get_command,write_scene,romio,headers
from reader import place
src,dst=map(Path,sys.argv[1:3]);b=Builder(src.read_bytes())
if len(sys.argv)>3 and sys.argv[3]=='canyon':
 # Native entrance walk must start beside the perch, rather than at the
 # canyon's distant original spawn. Audio, actors and geometry stay intact.
 sid=0x13;v=u('>2I',b.code,0x11e980+sid*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss));seen=set()
 for _,op,n,ptr in headers(s,2):
  p=ptr&0xffffff
  if op!=0 or p in seen:continue
  seen.add(p)
  for j in range(n):
   pack_into('>3h',s,p+j*16+2,-650,200,2785);pack_into('>h',s,p+j*16+10,-32768);pack_into('>H',s,p+j*16+14,0xdff)
 write_scene(b,sid,place(b,ss,s))
else:
 v=u('>2I',b.code,0x11e980+0x49*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss));_,_,p=get_command(s,0,0);pack_into('>3h',s,p+16+2,-600,105,0);pack_into('>h',s,p+16+10,0);pack_into('>H',s,p+16+14,0xdff);_,_,p=get_command(s,0,6);s[p+2]=1;s[p+3]=0;write_scene(b,0x49,place(b,ss,s))
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);dst.write_bytes(b.r.data)
