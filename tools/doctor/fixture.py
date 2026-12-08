"""Private test ROM: changes only initial player spawn coordinates, never shipped."""
from pathlib import Path
from struct import *
import argparse
from build import Builder
import romio
from helpers import headers
def fixture(source,scene,x,y,z,yaw,room=0):
 b=Builder(source);sc=bytearray(b.r.read(scene))
 for off,op,n,ptr in headers(sc,2):
  if op==0:
   for j in range(n):pack_into('>H6hH',sc,(ptr&0xffffff)+j*16,0,round(x),round(y),round(z),0,yaw,0,0xbff)
  if op==6:
   # Entrance list length comes from spawn command, not the command's count byte.
   # Existing room mapping is retained unless an explicit room is requested.
   if room is not None:
    count=next(nn for _,oo,nn,pp in headers(sc,2)if oo==0)
    for j in range(count):sc[(ptr&0xffffff)+j*2+1]=room
 b.place(scene,sc,False,True);romio.repair_checksum(b.r.data)
 return b.r.data
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('scene',type=int);p.add_argument('xyz',type=float,nargs=3);p.add_argument('--yaw',type=int,default=0);p.add_argument('--room',type=int,default=0);a=p.parse_args()
 a.output.write_bytes(fixture(a.source.read_bytes(),a.scene,*a.xyz,a.yaw,a.room))
