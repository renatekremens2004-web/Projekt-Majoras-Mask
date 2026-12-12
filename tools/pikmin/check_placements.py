import sys,math,json
from pathlib import Path
from struct import unpack_from as u
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,get_command
b=Builder(Path(sys.argv[1]).read_bytes());s=b.r.read(1229);_,_,h=get_command(s,0,3);h&=0xffffff;vc,vp,pc,pp=u('>H2xIH2xI',s,h+12);v=[u('>3h',s,(vp&0xffffff)+i*6)for i in range(vc)];polys=[]
for i in range(pc):
 p=u('>4H4h',s,(pp&0xffffff)+i*16)
 if p[5]>28000:polys.append((p[0],[v[j&8191]for j in p[1:4]]))
def floors(x,z):
 out=[]
 for kind,(a,b,c) in polys:
  den=(b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2])
  if not den:continue
  q=((b[2]-c[2])*(x-c[0])+(c[0]-b[0])*(z-c[2]))/den;r=((c[2]-a[2])*(x-c[0])+(a[0]-c[0])*(z-c[2]))/den
  if min(q,r,1-q-r)>=-1e-5:out.append((q*a[1]+r*b[1]+(1-q-r)*c[1],kind))
 return out
def clip(poly,y,above):
 out=[]
 for a,c in zip(poly,poly[1:]+poly[:1]):
  ina=(a[1]>=y)if above else(a[1]<=y);inc=(c[1]>=y)if above else(c[1]<=y)
  if ina:out.append(a)
  if ina!=inc:
   t=(y-a[1])/(c[1]-a[1]);out.append(tuple(a[j]+t*(c[j]-a[j])for j in range(3)))
 return out
def dist(poly,x,z):
 pts=[(p[0],p[2])for p in poly];signs=[(c[0]-a[0])*(z-a[1])-(c[1]-a[1])*(x-a[0])for a,c in zip(pts,pts[1:]+pts[:1])]
 area=abs(sum(a[0]*c[1]-c[0]*a[1]for a,c in zip(pts,pts[1:]+pts[:1])))
 if area>1e-8 and (min(signs)>=0 or max(signs)<=0):return 0
 best=1e9
 for a,c in zip(pts,pts[1:]+pts[:1]):
  dx,dz=c[0]-a[0],c[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(z-a[1])*dz)/max(dx*dx+dz*dz,1e-20)))
  best=min(best,math.hypot(x-a[0]-t*dx,z-a[1]-t*dz))
 return best

walls=[]
for i in range(pc):
 p=u('>4H4h',s,(pp&0xffffff)+i*16)
 if abs(p[5])<23000:walls.append([v[j&8191]for j in p[1:4]])
def clearance(x,y,z):
 d=99999
 for poly in walls:
  q=clip(clip(poly,y+1,True),y+9,False)
  if len(q)>=3:d=min(d,dist(q,x,z))
 return d
report=json.loads(Path(sys.argv[2]).read_text());result=[]
for row in report['placements']:
 x,y,z=row['position'];samples=[]
 for dx in range(-12,13,4):
  for dz in range(-12,13,4):
   assert any(abs(yy-y)<2 for yy,k in floors(x+dx,z+dz)),row
   samples.append(clearance(x+dx,y,z+dz))
 assert min(samples)>2,(row,min(samples))
 result.append(dict(row,minimumStaticWallClearance=min(samples),floorGridSamples=len(samples),floorConnectedGridVerified=True))
Path(sys.argv[3]).write_text(json.dumps(result,indent=2));print('verified',len(result),'Pikmin patrol areas')
