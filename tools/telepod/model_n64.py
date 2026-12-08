"""Purpose-built Telepod topology: continuous rings, shell, door and hinges.
No automatic decimation. Positions in game units, exported as sixteenths.
"""
from pathlib import Path
import math,json,sys
from bisect import bisect_right
pi=math.pi
triangles=[]
palette={'Hull':[83,91,98],'Ribs':[138,150,159],'Recess':[29,36,39],
         'Frame':[155,165,170],'Seal':[18,23,25],'Glass':[34,68,72],
         'Hose':[65,78,83],'Bolt':[171,180,185],'Red':[160,45,36]}
profile=[(0,25),(4,30),(10,32),(25,33),(42,31),(57,27),(63,24),(68,17),(72,0)]
def radius(y):
 i=max(0,min(len(profile)-2,bisect_right([p[0]for p in profile],y)-1));a,b=profile[i:i+2]
 return a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0])
def vertex(p,n,bone):return [.25,.25,*[x*16 for x in p],*n,bone]
def face(vs,name,bone,normals=None):
 for indices in[(0,1,2)]+([(0,2,3)]if len(vs)==4 else[]):
  a,b,c=[vs[i]for i in indices];u=[b[i]-a[i]for i in range(3)];v=[c[i]-a[i]for i in range(3)]
  n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];l=sum(x*x for x in n)**.5
  if l<1e-8:continue
  n=[x/l for x in n]
  triangles.append([name,[vertex(vs[i],normals[i]if normals else n,bone)for i in indices]])
def lathe(rows,start,end,segments,name,bone,inside=False):
 for (y,r),(yy,rr)in zip(rows,rows[1:]):
  for j in range(segments):
   t=start+(end-start)*j/segments;tt=start+(end-start)*(j+1)/segments
   p=[(r*math.sin(t),y,r*math.cos(t)),(r*math.sin(tt),y,r*math.cos(tt)),(rr*math.sin(tt),yy,rr*math.cos(tt)),(rr*math.sin(t),yy,rr*math.cos(t))]
   slope=(r-rr)/max(.001,yy-y);nl=(1+slope*slope)**.5
   ns=[(math.sin(k)/nl,slope/nl,math.cos(k)/nl)for k in[t,tt,tt,t]]
   if inside:p.reverse();ns=[tuple(-v for v in n)for n in reversed(ns)]
   face(p,name,bone,ns)
def box(lo,hi,name,bone):
 vs=[(hi[0]if k&1 else lo[0],hi[1]if k&2 else lo[1],hi[2]if k&4 else lo[2])for k in range(8)]
 for ids in[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:face([vs[i]for i in ids],name,bone)
def tube(points,r,name,bone,sides=8):
 for a,b in zip(points,points[1:]):
  d=[b[i]-a[i]for i in range(3)];l=sum(x*x for x in d)**.5;d=[x/l for x in d];up=(0,1,0)if abs(d[1])<.9 else(1,0,0)
  u=[d[1]*up[2]-d[2]*up[1],d[2]*up[0]-d[0]*up[2],d[0]*up[1]-d[1]*up[0]];l=sum(x*x for x in u)**.5;u=[x/l for x in u];v=[d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]]
  for j in range(sides):
   ns=[tuple(math.cos(t)*u[k]+math.sin(t)*v[k]for k in range(3))for t in[2*pi*j/sides,2*pi*(j+1)/sides]]
   pts=[tuple(p[k]+r*n[k]for k in range(3))for p,n in[(a,ns[0]),(b,ns[0]),(b,ns[1]),(a,ns[1])]]
   face(pts,name,bone,[ns[0],ns[0],ns[1],ns[1]])
def ident():return[[float(i==j)for j in range(4)]for i in range(4)]
# Main body opening faces +Z; back/sides share an uninterrupted angular grid.
a=50*pi/180
lathe([(y,radius(y))for y in[4,10,25,42,57,63]],a,2*pi-a,26,'Hull',0)
lathe([(y,radius(y)-1.4)for y in[4,10,25,42,57,63]],a,2*pi-a,26,'Recess',0,True)
# Dome and base are full circles, separate static mechanical parts.
lathe([(y,radius(y))for y in[63,66,69,71,72]],0,2*pi,36,'Hull',2)
lathe([(0,0),(0,27),(1,29),(3,31),(5,30)],0,2*pi,36,'Frame',6)
lathe([(4,0),(4,28)],0,2*pi,36,'Recess',6)
# Closed door is a curved panel; its entire mesh moves as one rigid component.
ys=[5,10,25,42,57,62]
lathe([(y,radius(y)+.35)for y in ys],-a,a,10,'Hull',1)
lathe([(y,radius(y)-.8)for y in ys],-a,a,10,'Recess',1,True)
# Static sill and lintel close the one-unit transition to dome/base.
lathe([(4,radius(4)),(5,radius(5))],-a,a,10,'Frame',0)
lathe([(62,radius(62)),(63,radius(63))],-a,a,10,'Frame',0)
for t in[-a,a]:
 for y,yy in zip([4,10,25,42,57],[10,25,42,57,63]):
  face([(r*math.sin(t),h,r*math.cos(t))for h,r in[(y,radius(y)),(yy,radius(yy)),(yy,radius(yy)-1.4),(y,radius(y)-1.4)]],'Frame',0)
# Raised rib bands with bevels; no collapsed triangles or thin diagonal scraps.
for y in range(10,60,5):
 rows=[(y-.7,radius(y-.7)),(y-.35,radius(y-.35)+1.4),(y+.35,radius(y+.35)+1.4),(y+.7,radius(y+.7))]
 lathe(rows,a,2*pi-a,26,'Ribs',0)
 lathe([(h,r+.35)for h,r in rows],-a,a,10,'Ribs',1)
# Frame strips around door sides and horizontal lintels.
for sign in[-1,1]:
 t=sign*a
 for y,yy in zip(ys,ys[1:]):
  p=[]
  for h,delta in[(y,0),(y,sign*.045),(yy,sign*.045),(yy,0)]:
   r=radius(h)+1.9;ang=t+delta;p.append((r*math.sin(ang),h,r*math.cos(ang)))
  face(p,'Frame',0)
for y in[5,62]:lathe([(y-.6,radius(y)+1.1),(y+.6,radius(y)+1.1)],-a,a,10,'Frame',0)
# Visible side hinge and piston: static hardware, outside the swinging door.
for y in[14,48]:box((-29,y,14),(-25,y+7,20),'Bolt',3)
tube([(-29,13,16),(-29,58,16)],1.2,'Frame',4)
# Rounded external cable on the opposite side, in muted industrial grey.
tube([(22,65,-10),(31,61,-9),(36,48,-8),(36,25,-7),(33,10,-4),(24,6,3)],1.5,'Hose',5)
# Door porthole. Flattened circular bezel faces forward, moving with door.
center=(9,48,31)
tube([(9,48,25),(9,48,31)],5.1,'Frame',1,sides=16)
for inner,outer,name in[(4.0,5.1,'Frame'),(0,3.8,'Glass')]:
 for j in range(16):
  t=2*pi*j/16;tt=2*pi*(j+1)/16
  pts=[(center[0]+r*math.cos(k),center[1]+r*math.sin(k),center[2])for r,k in[(inner,t),(outer,t),(outer,tt),(inner,tt)]]
  face(pts,name,1)
box((20,31,24),(22,38,27),'Frame',1)
box((20,43,23),(22,45,25),'Red',1)
# Two small seats/feet beneath the capsule keep the footprint readable.
box((-22,0,-18),(-14,3,-8),'Recess',6);box((14,0,-18),(22,3,-8),'Recess',6)
poses=[]
hx,hz=-radius(33)*math.sin(a),radius(33)*math.cos(a)
for frame in range(49):
 alpha=frame/48;s=alpha*alpha*(3-2*alpha);theta=-112*pi/180*s;c,sn=math.cos(theta),math.sin(theta)
 m=ident();m[0][0]=c;m[0][2]=sn;m[2][0]=-sn;m[2][2]=c
 m[0][3]=(hx-c*hx-sn*hz)*16;m[2][3]=(hz+sn*hx-c*hz)*16
 poses.append([ident(),m,ident(),ident(),ident(),ident(),ident()])
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
(out/'pod.json').write_text(json.dumps({'triangles':triangles,'palette':palette,'poses':poses,'construction':'continuous revolved shell, bevelled ribs and rigid curved door; no decimation'}))
print('Purpose-built Telepod:',len(triangles),'triangles, 36-segment dome, continuous bevelled ribs.')
