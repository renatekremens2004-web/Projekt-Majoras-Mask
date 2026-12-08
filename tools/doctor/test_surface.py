"""Check serialized N64 tiles, winding and coplanar surface intersections."""
import sys,tempfile
from pathlib import Path
from struct import unpack_from
from collections import defaultdict
from PIL import Image
import mesh

def commands(data,offset):
 while True:
  a,b=unpack_from('>2I',data,offset);offset+=8
  yield a,b
  if a>>24==0xdf:return

def parts(data,model):return [b&0xffffff for a,b in commands(data,model)if a>>24==0xde]

with tempfile.TemporaryDirectory()as tmp:
 p=Path(tmp)/'gradient.png';im=Image.new('RGBA',(128,128))
 im.putdata([(x*2,y*2,(x+y)&255,255)for y in range(128)for x in range(128)]);im.save(p)
 def v(s,t):return (s,t,s*500,t*500,0,0,0,1,1,*([0]*19))
 data,model,report=mesh.convert({('Head',str(p)):[(v(0,0),v(1,0),v(1,1)),(v(0,0),v(1,1),v(0,1))]},True)
 tiles=[]
 for part in parts(data,model):
  tex=next(b&0xffffff for a,b in commands(data,part)if a>>24==0xfd)
  tiles.append(unpack_from('>1024H',data,tex))
 assert len(tiles)==16
 for x in range(4):
  for y in range(4):
   tile=tiles[x*4+y]
   if x<3:assert all(tile[row*32+31]==tiles[(x+1)*4+y][row*32]for row in range(32))
   if y<3:assert tile[-32:]==tiles[x*4+y+1][:32]
 print('PASS all horizontal/vertical bilinear tile borders share identical RGBA16 texels.')

def overlap(a,b):
 area=lambda p:sum(x[0]*y[1]-x[1]*y[0]for x,y in zip(p,p[1:]+p[:1]))/2
 if area(b)<0:b=list(reversed(b))
 out=list(a)
 for p,q in zip(b,b[1:]+b[:1]):
  if not out:return 0
  old=out;out=[]
  cross=lambda v:(q[0]-p[0])*(v[1]-p[1])-(q[1]-p[1])*(v[0]-p[0])
  for u,v in zip(old,old[1:]+old[:1]):
   d,e=cross(u),cross(v)
   if d>=-1e-8:out.append(u)
   if (d>=-1e-8)!=(e>=-1e-8):
    t=d/(d-e);out.append((u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1])))
 return abs(area(out))if len(out)>=3 else 0

data,model,report=mesh.tardis(Path(__file__).resolve().parents[2]/'assets/Doctor-in-Termina')
planes=defaultdict(list);count=0
for part in parts(data,model):
 cache={}
 for a,b in commands(data,part):
  if a>>24==1:
   n=(a>>12)&255;end=(a>>1)&127
   for j in range(n):cache[end-n+j]=unpack_from('>3hH2h4b',data,(b&0xffffff)+j*16)
  for word in ([a,b]if a>>24==6 else [a]if a>>24==5 else []):
   tri=[cache[((word>>shift)&255)//2]for shift in[16,8,0]];count+=1
   u=[tri[1][k]-tri[0][k]for k in range(3)];v=[tri[2][k]-tri[0][k]for k in range(3)]
   normal=tri[0][6:9];cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
   assert sum(x*y for x,y in zip(normal,cross))>0,'wrong backface winding'
   axis=max(range(3),key=lambda k:abs(normal[k]))
   if all(p[axis]==tri[0][axis]for p in tri):
    axes=[k for k in range(3)if k!=axis];planes[(axis,normal[axis]>0,tri[0][axis])].append([tuple(p[k]for k in axes)for p in tri])
for key,triangles in planes.items():
 for i,a in enumerate(triangles):
  for b in triangles[:i]:assert overlap(a,b)<1e-5,('coplanar fighting faces',key)
assert count==798
print('PASS all 798 serialized TARDIS triangles have outward winding; no overlapping same-facing axis-aligned coplanar triangles.')
