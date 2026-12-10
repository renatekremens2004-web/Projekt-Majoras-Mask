import sys,struct,json,collections,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'layton'));from reader import *
from build_native import Builder,get_command
b=Builder(Path(sys.argv[1]).read_bytes());s=b.r.read(1305);_,_,h=get_command(s,0,3);nv,vp,nf,fp=struct.unpack_from('>H2xIH2xI',s,h+12);v=np.array([struct.unpack_from('>3h',s,(vp&0xffffff)+6*i)for i in range(nv)]);f=[];walls=[]
for j in range(nf):
 _,a,c,d,nx,ny,nz,dist=struct.unpack_from('>4H4h',s,(fp&0xffffff)+16*j);vv=v[[a&8191,c&8191,d&8191]]
 if ny>15000:f.append(vv)
 elif abs(ny)<10000 and vv[:,1].min()<180 and vv[:,1].max()>128:walls.append(vv)
def floor(x,z):
 ys=[]
 for vv in f:
  a,c,d=vv;mat=np.column_stack(((c-a)[[0,2]],(d-a)[[0,2]]));det=np.linalg.det(mat)
  if abs(det)<.01:continue
  q=np.linalg.solve(mat,np.array([x,z])-a[[0,2]])
  if min(q)>=-.001 and sum(q)<=1.001:
   y=a[1]+q[0]*(c-a)[1]+q[1]*(d-a)[1]
   if 112<=y<=135:ys.append(y)
 return max(ys)if ys else None
def wallnear(x,z):
 for vv in walls:
  # Slice sloping walls at the spider's actual body heights. Projecting an
  # entire ceiling triangle incorrectly made the middle of the room impassable.
  for height in (132,148):
   pts=[]
   for a,c in zip(vv,np.roll(vv,1,axis=0)):
    if (a[1]<=height<c[1])or(c[1]<=height<a[1]):
     q=a+(c-a)*(height-a[1])/(c[1]-a[1]);pts.append(q[[0,2]])
   if len(pts)!=2:continue
   a,c=pts;d=c-a;dd=np.dot(d,d)
   if dd<1:continue
   t=np.clip(np.dot(np.array([x,z])-a,d)/dd,0,1)
   if np.linalg.norm(np.array([x,z])-a-t*d)<36:return True
 return False

nodes=[]
for z in range(-2770,-2210,50):
 for x in range(-250,251,50):
  y=floor(x,z)
  if y is not None and not wallnear(x,z):nodes.append((x,round(y),z))
ix={(x,z):i for i,(x,y,z)in enumerate(nodes)};adj=[[ix[(x+dx,z+dz)]for dx,dz in ((50,0),(-50,0),(0,50),(0,-50))if (x+dx,z+dz)in ix]for x,y,z in nodes];start=min(range(len(nodes)),key=lambda i:nodes[i][0]**2+(nodes[i][2]+2370)**2);seen={start};todo=[start]
for i in todo:
 for j in adj[i]:
  if j not in seen:seen.add(j);todo.append(j)
nodes=[nodes[i]for i in sorted(seen)];assert len(nodes)<256
ix={(x,z):i for i,(x,y,z)in enumerate(nodes)};adj=[[ix[(x+dx,z+dz)]for dx,dz in ((50,0),(-50,0),(0,50),(0,-50))if (x+dx,z+dz)in ix]for x,y,z in nodes];n=len(nodes);hops=bytearray(n*n)
for src in range(n):
 todo=[src];seen={src};first={src:src}
 for i in todo:
  for j in adj[i]:
   if j not in seen:seen.add(j);todo.append(j);first[j]=j if i==src else first[i]
 for dst in range(n):hops[src*n+dst]=first[dst]
p=Path(sys.argv[2]);p.mkdir(parents=True,exist_ok=True);(p/'nav.json').write_text(json.dumps(nodes));(p/'nav.bin').write_bytes(struct.pack('>I',n)+b''.join(struct.pack('>3h',*v)for v in nodes)+hops);print('NAV',n,'nodes', 'bounds',np.min(nodes,axis=0),np.max(nodes,axis=0),'bytes',4+6*n+n*n)
