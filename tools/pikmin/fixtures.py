from pathlib import Path
from struct import pack_into
import sys
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from reader import *
from build_native import Builder,headers,write_scene
source,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
for room,x,y,z in [(0,0,-1605,-1740),(1,30,-1185,-390),(3,-1200,-1185,-780),(9,-1095,0,-255)]:
 b=Builder(source.read_bytes());s=bytearray(b.r.read(1229))
 for at,op,n,ptr in headers(s,2):
  p=ptr&0xffffff
  if op==0:pack_into('>3h',s,p+2,x+12,y,z+22);pack_into('>h',s,p+10,-28000);pack_into('>H',s,p+14,0xdff)
  if op==6:s[p]=0;s[p+1]=room
 write_scene(b,0x1b,place(b,1229,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/f'Room-{room}.z64').write_bytes(b.r.data)
