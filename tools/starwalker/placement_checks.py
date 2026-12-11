import sys,json,math
from pathlib import Path
from struct import unpack_from
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'jabu-stomach')];from reader import *;from install import *
assert len(sys.argv)==4, 'placement_checks.py ROM BUILD.json OUTPUT.json'
b=Builder(Path(sys.argv[1]).read_bytes());report=json.load(open(sys.argv[2]));result=[]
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
for index,row in enumerate(report['placements']):
 if index not in (0,1,2,4,6,7):continue
 scene=b.r.read(row['sceneSlot']);_,_,h=get_command(scene,0,3);vc,vp,pc,pp=unpack_from('>H2xIH2xI',scene,h+12);v=[unpack_from('>3h',scene,(vp&0xffffff)+i*6)for i in range(vc)];x,y,z=row['position'];inverted=row['name']=='Stone-Tower-Inverted';lo,hi=(y-41,y-1)if inverted else(y+1,y+41);walls=[];surfaces=[]
 for i in range(pc):
  p=unpack_from('>4H4h',scene,(pp&0xffffff)+i*16);poly=[v[j&8191]for j in p[1:4]]
  if abs(p[5])<23000:
   q=clip(clip(poly,lo,True),hi,False)
   if len(q)>=3:walls.append(dist(q,x,z))
  else:
   a,c,d=poly;den=(c[2]-d[2])*(a[0]-d[0])+(d[0]-c[0])*(a[2]-d[2])
   if not den:continue
   u=((c[2]-d[2])*(x-d[0])+(d[0]-c[0])*(z-d[2]))/den;w=((d[2]-a[2])*(x-d[0])+(a[0]-d[0])*(z-d[2]))/den
   if min(u,w,1-u-w)>=-1e-5:surfaces.append((u*a[1]+w*c[1]+(1-u-w)*d[1],p[5]))
 touching=[yy for yy,ny in surfaces if abs(yy-y)<1.1 and (ny<0 if inverted else ny>0)]
 clearance=min(walls)if walls else 99999
 r={'name':row['name'],'room':row['room'],'position':row['position'],'wallClearanceFromOrigin':round(clearance,2),'horizontalModelRadiusWithIdleAllowance':22,'modelClearsStaticWalls':clearance>=22,'touchingCeiling'if inverted else'touchingFloor':bool(touching)};result.append(r)
 print(r)
assert all(r['modelClearsStaticWalls']and r.get('touchingFloor',r.get('touchingCeiling',False))for r in result)
# Both library spiders stay within these 70-unit home bounds. Their conservative
# 110-unit body/leg radius plus the guest's 22 units leaves ample clearance.
coast=next(r for r in result if r['name']=='Oceanside-Spider-House');x,y,z=coast['position'];distances=[]
for hx,hz in [(-890,-1030),(-470,-1190)]:
 distance=math.hypot(max(abs(x-hx)-70,0),max(abs(z-hz)-70,0));distances.append(round(distance-110-22,2))
assert min(distances)>0
coast['minimumLegClearanceOutsideFullSpiderPatrolBounds']=min(distances)
Path(sys.argv[3]).write_text(json.dumps(result,indent=2))
