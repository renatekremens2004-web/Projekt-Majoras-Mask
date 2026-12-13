import sys,argparse
from pathlib import Path
from struct import unpack_from as u,pack_into
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,headers,append,write_scene,romio
from reader import place
ap=argparse.ArgumentParser(description='Isolated native test start; never used in the production ROM.')
for name in('src','dst','sid','room','x','y','z'):ap.add_argument(name)
ap.add_argument('--cleared-wart',action='store_true',help='Omit Wart in the reward test only.')
args=ap.parse_args();src,dst,sid,room,x,y,z=(getattr(args,n)for n in('src','dst','sid','room','x','y','z'));sid=int(sid,0);room=int(room);b=Builder(Path(src).read_bytes());v=u('>2I',b.code,0x11e980+sid*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss))
for at,op,n,ptr in headers(s,2):
 p=ptr&0xffffff
 if op==0:
  for j in range(n):pack_into('>3h',s,p+16*j+2,*map(int,[x,y,z]));pack_into('>h',s,p+16*j+10,-32768);pack_into('>H',s,p+16*j+14,0x2ff if sid==0x38 else 0xdff)
 if op==6:
  s[p]=0;s[p+1]=room
if args.cleared_wart:
 assert(sid,room)==(0x49,7)
 rp=next(ptr&0xffffff for _,op,_,ptr in headers(s,2)if op==4);rv=u('>2I',s,rp+room*8);rs=next(i for i,e in enumerate(b.r.entries)if e[:2]==rv);r=bytearray(b.r.read(rs))
 for at,op,n,ptr in list(headers(r,3)):
  if op!=1:continue
  p=ptr&0xffffff;rows=[r[p+j*16:p+(j+1)*16]for j in range(n)if u('>H',r,p+j*16)[0]&2047!=0x12c]
  r[at+1]=len(rows);pack_into('>I',r,at+4,0x03000000|append(r,b''.join(rows),4))
 pack_into('>2I',s,rp+room*8,*place(b,rs,r))
write_scene(b,sid,place(b,ss,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);Path(dst).write_bytes(b.r.data)
