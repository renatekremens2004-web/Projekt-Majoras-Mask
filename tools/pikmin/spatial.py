"""Flat, dry floor and wall-clearance checks for tiny actor groups."""
from struct import unpack_from as u
import math
from build_native import get_command
class Collision:
 def __init__(self,s):
  _,_,p=get_command(s,0,3);vc,vp,pc,pp=u('>H2xIH2xI',s,p+12);v=[u('>3h',s,vp%0x1000000+i*6)for i in range(vc)];self.floors=[];self.walls=[];self.water=[]
  for i in range(pc):
   t,a,c,d,nx,ny,nz,dist=u('>4H4h',s,pp%0x1000000+i*16);pts=[v[j&8191]for j in(a,c,d)]
   if ny>32000:self.floors.append(pts)
   elif abs(ny)<23000:self.walls.append(pts)
  wc,wp=u('>H2xI',s,p+36)
  if wp and wc<100:
   for i in range(wc):self.water.append(u('>5h2xI',s,wp%0x1000000+i*16))
 def floor(self,x,z,y):
  hits=[]
  for a,c,d in self.floors:
   den=(c[2]-d[2])*(a[0]-d[0])+(d[0]-c[0])*(a[2]-d[2])
   if not den:continue
   q=((c[2]-d[2])*(x-d[0])+(d[0]-c[0])*(z-d[2]))/den;r=((d[2]-a[2])*(x-d[0])+(a[0]-d[0])*(z-d[2]))/den
   if min(q,r,1-q-r)>=-1e-5:hits.append(q*a[1]+r*c[1]+(1-q-r)*d[1])
  return min(hits,key=lambda yy:abs(yy-y))if hits else None
 def dry(self,x,z,y,room):
  return all(not(a<=x<=a+w and c<=z<=c+d and ((flags>>13)&63)in(room,63)and surf>y-4)for a,surf,c,w,d,flags in self.water)
 def clear(self,x,y,z):
  for tri in self.walls:
   if max(p[1]for p in tri)<y+1 or min(p[1]for p in tri)>y+10:continue
   for a,c in zip(tri,tri[1:]+tri[:1]):
    dx,dz=c[0]-a[0],c[2]-a[2];t=max(0,min(1,((x-a[0])*dx+(z-a[2])*dz)/max(1,dx*dx+dz*dz)))
    if math.hypot(x-a[0]-t*dx,z-a[2]-t*dz)<30:return False
  return True
 def safe(self,x,y,z,room):
  yy=self.floor(x,z,y)
  return yy is not None and abs(yy-y)<2 and self.dry(x,z,y,room)and self.clear(x,y,z)and all((q:=self.floor(x+math.cos(a)*25,z+math.sin(a)*25,y))is not None and abs(q-y)<2 for a in[math.tau*j/12 for j in range(12)])
