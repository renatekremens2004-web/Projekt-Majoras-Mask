import sys
from pathlib import Path
from struct import *
import numpy as np
sys.path[:0]=['/workspace/Fortschritt-DEBUG','/workspace/scratch/dritter-bruder']
import romio
from build68 import headers,polygon_floor
romio.DMA_OFFSET=0x1a8d0;r=romio.Rom(Path('/tmp/bernd/test.z64').read_bytes())
def distance(ss,x,y,z):
 d=r.read(ss);ptr=next(p&0xffffff for _,op,n,p in headers(d,2)if op==3);nv,vp,nt,tp=unpack_from('>H2xIH2xI',d,ptr+12);v=np.array([unpack_from('>3h',d,(vp&0xffffff)+i*6)for i in range(nv)],dtype=float)
 best=1e9;point=np.array([x,y+28,z])
 for i in range(nt):
  _,a,b,c,nx,ny,nz,dd=unpack_from('>4H4h',d,(tp&0xffffff)+i*16)
  if abs(ny)>8000:continue
  a,b,c=v[[a&8191,b&8191,c&8191]];ab=b-a;ac=c-a;normal=np.cross(ab,ac);den=normal@normal
  if not den:continue
  q=point-normal*((point-a)@normal)/den
  if all(np.dot(np.cross(e2-e1,q-e1),normal)>=-1e-5 for e1,e2 in[(a,b),(b,c),(c,a)]):best=min(best,np.linalg.norm(point-q))
  for u,w in[(a,b),(b,c),(c,a)]:
   delta=w-u;t=np.clip(((point-u)@delta)/max(delta@delta,1e-9),0,1);best=min(best,np.linalg.norm(point-u-t*delta))
 return best
for ss,pos in [(1531,(1190,100,-790)),(1277,(-5200,67,1450)),(1379,(-70,61,-1220)),(1438,(-620,14,800)),(1351,(1200,80,4400)),(1186,(-230,-367,4600))]:print(ss,pos,round(distance(ss,*pos),1),flush=True)
f=polygon_floor(r.read(1379))
for x,z in[(80,-1150),(100,-1250),(120,-1100),(0,-1100),(100,-1400)]:
 try:y=f(x,61,z);print('candidate',x,round(y),z,round(distance(1379,x,y,z),1),flush=True)
 except AssertionError:pass
