"""Move the Great Bay helper group out of the cramped waterwheel alcove."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'pikmin'),str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,append,headers,get_command,write_scene,romio
from reader import place
from spatial import Collision
src,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());v=u('>2I',b.code,0x11e980+0x49*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss));_,_,rp=get_command(s,0,4);pos=(2745,-675,-1200);assert Collision(s).safe(*pos,9)
changes=[]
for room in(8,9):
 vr=u('>2I',s,rp+room*8);rs=next(i for i,e in enumerate(b.r.entries)if e[:2]==vr);r=bytearray(b.r.read(rs));lists={};removed=0;added=0
 for at,op,n,ptr in list(headers(r,3)):
  if op!=1:continue
  p=ptr&0xffffff
  if p not in lists:
   keep=b''.join(r[p+j*16:p+(j+1)*16]for j in range(n)if u('>H',r,p+j*16)[0]&0x7ff!=0x45);removed=max(removed,n-len(keep)//16)
   extra=b''
   if room==9:
    x,y,z=pos;extra=b''.join(pack('>H6hH',0x45,x+dx,y,z+dz,7,127,127,j)for j,(dx,dz)in enumerate([(-4,-3),(4,-3),(0,4)]));added=3
   lists[p]=(append(r,keep+extra,4),(len(keep)+len(extra))//16)
  where,count=lists[p];r[at+1]=count;pack_into('>I',r,at+4,0x03000000|where)
 pack_into('>2I',s,rp+room*8,*place(b,rs,r));changes.append({'room':room,'slot':rs,'removed':removed,'added':added})
assert changes[0]['removed']==3 and changes[1]['added']==3;write_scene(b,0x49,place(b,ss,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data);report={'scene':0x49,'sceneSlot':ss,'newRoom':9,'position':pos,'changes':changes,'sceneGeometryRetained':True,'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest()};(out/'build.json').write_text(json.dumps(report,indent=2));print(report)
