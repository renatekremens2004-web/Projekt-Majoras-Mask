"""Bake the supplied room's rest-pose matrices, retaining its native materials."""
from struct import pack,unpack_from
import numpy as np
import math
from original_room import read_matrix,point,write_matrix
from build_native import append,segment_ptr,get_command
from helpers import batches,tri_bits

def clip(poly,axis,bound,sign):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  da=(a[axis]-bound)*sign;db=(b[axis]-bound)*sign
  if da>=-1e-6:out.append(a)
  if (da>=0)!=(db>=0):
   t=da/(da-db);out.append(a+(b-a)*t)
 return out

def subtract_door(poly):
 # Native rear aperture, rectangular and low enough to read as a stomach valve.
 remaining=poly;outside=[]
 for axis,bound,sign in[(0,-42,1),(0,42,-1),(1,-321,1),(1,-238,-1)]:
  if not remaining:break
  other=clip(remaining,axis,bound,-sign)
  if len(other)>2:outside.append(other)
  remaining=clip(remaining,axis,bound,sign)
 return outside

def bake(room,index):
 _,_,shape=get_command(room,0,0xa);entries=unpack_from('>I',room,shape+4)[0]&0xffffff;root=unpack_from('>I',room,entries)[0]
 bounds=[];cache={};matrix=np.eye(4);calls=[];faces=[];rear=0;count=0;vertex_data=bytearray();blocks={}
 identity=segment_ptr(3,append(room,write_matrix(np.eye(4).tolist()),16));calls.append((0xda380003,identity))
 def emit_triangle(v):
  nonlocal rear,count
  vv=[]
  for xyz,uv,col in v:
   x,y,z=point(*xyz);vv.append(np.array([x*.72,-320 if y< -310 else y,z*.72,*uv,*col],float))
  bounds.extend(p[:3].copy()for p in vv)
  isrear=all(p[2]<-240 for p in vv)
  polys=subtract_door(vv)if index<2 and isrear else[vv]
  if isrear:rear+=1
  triangles=[]
  for poly in polys:
   for j in range(1,len(poly)-1):
    tri=[]
    for p in[poly[0],poly[j],poly[j+1]]:
     p=p.copy();p[1]-=40*index;p[2]-=600*index
     tri.append(tuple(int(round(q))for q in p))
    if np.linalg.norm(np.cross(np.subtract(tri[1][:3],tri[0][:3]),np.subtract(tri[2][:3],tri[0][:3])))>0:triangles.append(tri)
  for vertices,tt in batches(triangles):
   raw=b''.join(pack('>3hH2h4B',*p[:3],0,*p[3:])for p in vertices)
   if raw not in blocks:blocks[raw]=append(vertex_data,raw,16)
   ptr=segment_ptr(13,blocks[raw]);calls.append((0x01000000|(len(vertices)<<12)|(len(vertices)<<1),ptr))
   for i in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[i]),tri_bits(*tt[i+1]))if i+1<len(tt)else(0x05000000|tri_bits(*tt[i]),0))
   count+=len(tt)
 def walk(ptr):
  nonlocal matrix
  at=ptr&0xffffff
  while True:
   a,b=unpack_from('>2I',room,at);op=a>>24
   if op==0xda:
    if b==0x800fcd00:matrix=np.eye(4)
    elif b>>24==3:matrix=np.array(read_matrix(room,b&0xffffff))
    elif b==0x0d000000:pass # The old experiment incorrectly deformed the whole skin.
    else:raise AssertionError(hex(b))
   elif op==1:
    n=(a>>12)&255;dest=((a>>1)&127)-n
    for j in range(n):
     x,y,z,_,u,v,r,g,bb,alpha=unpack_from('>3hH2h4B',room,(b&0xffffff)+j*16);xyz=(np.array([x,y,z,1])@matrix)[:3];cache[dest+j]=(xyz,(u,v),(r,g,bb,alpha))
   elif op in(5,6):
    for word in([a]if op==5 else[a,b]):emit_triangle([cache[((word>>shift)&255)//2]for shift in(16,8,0)])
   elif op==0xde:
    walk(b)
    if a&0x10000:break
   elif op==0xdf:break
   elif op not in(0xd8,3):calls.append((a,b))
   at+=8
 walk(root);calls.append((0xdf000000,0))
 # Static floor and doorway triangles need only one vertex copy.
 animated=bytearray();relocate={};static_bytes=0
 for raw,off in blocks.items():
  fixed=True
  for at in range(0,len(raw),16):
   x,y,z=unpack_from('>3h',raw,at);ly=y+40*index;lz=z+600*index
   if ly>-310 and -235<lz<100:fixed=False
  if fixed:relocate[off]=segment_ptr(3,append(room,raw,16));static_bytes+=len(raw)
  else:relocate[off]=segment_ptr(13,append(animated,raw,16))
 calls=[(a,relocate[b&0xffffff])if a>>24==1 and b>>24==13 else(a,b)for a,b in calls]
 vertex_data=animated
 dl=segment_ptr(3,append(room,b''.join(pack('>2I',*v)for v in calls),8))
 # One shared material/display-list topology, sixteen small vertex poses.
 # Never deform the floor, mouth seam, or either streaming aperture.
 poses=[]
 for frame in range(16):
  raw=bytearray(vertex_data);phase=2*math.pi*(frame/16+index/6)
  for at in range(0,len(raw),16):
   x,y,z=unpack_from('>3h',raw,at);ly=y+40*index;lz=z+600*index
   height=np.clip((ly+310)/85,0,1);seam=min(np.clip((100-lz)/55,0,1),np.clip((lz+235)/55,0,1));weight=float(height*seam)
   wave=math.sin(phase+lz*.007)
   xx=x*(1+.024*weight*wave);yy=y+4.5*weight*math.sin(phase+.5);zz=z+2.5*weight*wave
   raw[at:at+6]=pack('>3h',round(xx),round(yy),round(zz))
  poses.append(segment_ptr(3,append(room,raw,16)))
 return dl,poses,{'triangles':count,'rearTriangles':rear,'staticVertexBytes':static_bytes,'vertexBytesPerPose':len(vertex_data),'poseCount':16,'maxWallDisplacement':7,'floorAndAperturesStatic':True,'bounds':[np.min(bounds,axis=0).tolist(),np.max(bounds,axis=0).tolist()],'zPlanes':sorted(set(round(p[2],1)for p in bounds))}

def collision_faces(source,index):
 from original_room import collision
 out=[]
 for kind,face in collision(source):
  vv=[np.array([x*.72,y,z*.72])for x,y,z in face];isrear=all(p[2]<-240 for p in vv)
  for poly in(subtract_door(vv)if index<2 and isrear else[vv]):
   for j in range(1,len(poly)-1):
    tri=[(round(p[0]),round(p[1])-40*index,round(p[2])-600*index)for p in[poly[0],poly[j],poly[j+1]]]
    if len(set(tri))==3 and np.linalg.norm(np.cross(np.subtract(tri[1],tri[0]),np.subtract(tri[2],tri[0])))>0:out.append((0,tri))
 return out
