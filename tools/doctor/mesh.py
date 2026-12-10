from pathlib import Path
from struct import pack
from collections import defaultdict,Counter
from PIL import Image
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'joko-klaas'))
from helpers import batches,tri_bits
def clip(poly,axis,bound,greater):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  aa=a[axis]>=bound-1e-8 if greater else a[axis]<=bound+1e-8
  bb=b[axis]>=bound-1e-8 if greater else b[axis]<=bound+1e-8
  if aa:out.append(a)
  if aa!=bb:
   t=(bound-a[axis])/(b[axis]-a[axis]);out.append(tuple(x+(y-x)*t for x,y in zip(a,b)))
 return out
def edge_key(a,b):
 p,q=(tuple(round(x,6)for x in v[2:5])for v in[a,b])
 return (p,q)if p<q else(q,p)
def edge_cuts(groups,texture_sizes=None):
 edges=defaultdict(set);owners=defaultdict(list)
 for (mat,path),tris in groups.items():
  divisions=4 if mat=='Head'else 1 if mat in['Eye','Bowtie']else 2
  for tri in tris:
   for a,b in zip(tri,tri[1:]+tri[:1]):
    key=edge_key(a,b);forward=tuple(round(x,6)for x in a[2:5])==key[0];own=set()
    for axis in[0,1]:
     x,y=(min(1,max(0,v[axis]))for v in[a,b])
     if abs(y-x)<1e-12:continue
     divisor=texture_sizes[mat][axis]//32 if texture_sizes and mat in texture_sizes else divisions
     for k in range(1,divisor):
      t=(k/divisor-x)/(y-x)
      if 1e-7<t<1-1e-7:own.add(round(t if forward else 1-t,7))
    edges[key].update(own);owners[key].append(own)
 return edges,sum(len(v)>1 and any(x!=v[0]for x in v[1:])for v in owners.values())
def stitch(poly,tri,edges):
 canonical=[]
 for p in poly:
  for a,b in zip(tri,tri[1:]+tri[:1]):
   d=[b[k]-a[k]for k in range(2,5)];length=sum(x*x for x in d)
   if length<1e-12:continue
   t=sum((p[k+2]-a[k+2])*d[k]for k in range(3))/length
   if -1e-7<=t<=1+1e-7 and all(abs(p[k+2]-a[k+2]-t*d[k])<2e-5 for k in range(3)):
    key=edge_key(a,b);forward=tuple(round(x,6)for x in a[2:5])==key[0];c=round(t if forward else 1-t,7)
    p=(*p[:2],*[x+(y-x)*c for x,y in zip(*key)],*p[5:]);break
  canonical.append(p)
 poly=canonical
 out=[];added=0
 for p,q in zip(poly,poly[1:]+poly[:1]):
  out.append(p)
  for a,b in zip(tri,tri[1:]+tri[:1]):
   d=[b[k]-a[k]for k in range(2,5)];length=sum(x*x for x in d)
   if length<1e-12:continue
   t=[sum((v[k+2]-a[k+2])*d[k]for k in range(3))/length for v in[p,q]]
   if any(x< -1e-7 or x>1+1e-7 for x in t):continue
   if any(abs(v[k+2]-a[k+2]-alpha*d[k])>2e-5 for v,alpha in zip([p,q],t)for k in range(3)):continue
   key=edge_key(a,b);forward=tuple(round(x,6)for x in a[2:5])==key[0]
   cuts=sorted((c if forward else 1-c for c in edges[key]),reverse=t[1]<t[0])
   for c in cuts:
    if min(t)+1e-7<c<max(t)-1e-7:
     v=list(x+(y-x)*c for x,y in zip(a,b));canonical=c if forward else 1-c
     v[2:5]=[x+(y-x)*canonical for x,y in zip(*key)];out.append(tuple(v));added+=1
   break
 return out,added
def triangulate(poly):
 # Ear clipping retains collinear boundary nodes; a corner fan can skip them.
 pts=list(poly);normal=[0.,0.,0.]
 for a,b in zip(pts,pts[1:]+pts[:1]):
  for k in range(3):normal[k]+=(a[(k+1)%3+2]-b[(k+1)%3+2])*(a[(k+2)%3+2]+b[(k+2)%3+2])
 axis=max(range(3),key=lambda k:abs(normal[k]));axes=[k+2 for k in range(3)if k!=axis]
 cross=lambda a,b,c:(b[axes[0]]-a[axes[0]])*(c[axes[1]]-a[axes[1]])-(b[axes[1]]-a[axes[1]])*(c[axes[0]]-a[axes[0]])
 area=sum(a[axes[0]]*b[axes[1]]-a[axes[1]]*b[axes[0]]for a,b in zip(pts,pts[1:]+pts[:1]));sign=1 if area>0 else -1
 out=[]
 while len(pts)>3:
  for j,b in enumerate(pts):
   a,c=pts[j-1],pts[(j+1)%len(pts)]
   if cross(a,b,c)*sign<=1e-8:continue
   if any(all(cross(x,y,p)*sign>=-1e-8 for x,y in[(a,b),(b,c),(c,a)])for k,p in enumerate(pts)if k not in[(j-1)%len(pts),j,(j+1)%len(pts)]):continue
   out.append((a,b,c));del pts[j];break
  else:raise AssertionError('Could not retain all stitched boundary vertices')
 if len(pts)==3:out.append(tuple(pts))
 return out
def doctor(root):
 data=json.loads((root/'doctor-geometry.json').read_text());groups=defaultdict(list)
 votes=defaultdict(Counter);normals=defaultdict(list)
 for mat,pts in data['triangles']:
  for p in pts:
   pos=tuple(round(x)for x in p[2:5]);votes[pos][p[8]]+=1;normals[(mat,pos)].append(p[5:8])
 joints={p:max(v,key=lambda j:(v[j],-j))for p,v in votes.items()}
 for mat,pts in data['triangles']:
  path=Path(data['textures'][mat]);path=path if path.is_absolute()else root/path
  corners=[]
  for p in pts:
   pos=tuple(round(x)for x in p[2:5]);ns=[n for n in normals[(mat,pos)]if sum(a*b for a,b in zip(n,p[5:8]))>.8660254]
   n=[sum(v[k]for v in ns)for k in range(3)];length=max(1e-9,sum(x*x for x in n)**.5);n=[x/length for x in n]
   # Clip the same integer geometry that the RSP will actually receive.
   corners.append(tuple([*p[:2],*pos]+n+[int(j==joints[pos])for j in range(20)]))
  groups[(mat,str(path))].append(corners)
 result=convert(groups,True)
 result[2]['sharedPositionBoneFixes']=sum(p[8]!=joints[tuple(round(x)for x in p[2:5])]for mat,pts in data['triangles']for p in pts)
 return result
def tardis(root):
 path=root/'tardis/model';v=[];uv=[];norm=[];faces=[];group='';records=[]
 for l in (path/'tardis.obj').read_text().splitlines():
  p=l.split()
  if not p:continue
  if p[0]=='v':v.append(tuple(map(float,p[1:4])))
  elif p[0]=='vt':uv.append(tuple(map(float,p[1:3])))
  elif p[0]=='vn':norm.append(tuple(map(float,p[1:4])))
  elif p[0]=='g':group=' '.join(p[1:])
  elif p[0]=='f':
   ind=[tuple(int(t)-1 for t in s.split('/'))for s in p[1:]]
   for j in range(1,len(ind)-1):
    corners=[]
    for vi,ti,ni in[ind[0],ind[j],ind[j+1]]:
     x,y,z=v[vi];s,t=uv[ti];nx,ny,nz=norm[ni]
     corners.append((s,1-t,(x+8)*110/28*16,y*110/28*16,(z+8)*110/28*16,nx,ny,nz))
    records.append((group,corners))
 # Exact duplicate faces and coplanar Cubik decorations otherwise fight for
 # the same depth value. Keep the last duplicate and separate overlapping
 # outward planes by 1/8 world unit per layer, without inflating the object.
 unique={}
 for g,tri in records:unique[(tuple(sorted(tuple(p[2:5])for p in tri)),tuple(tri[0][5:8]))]=(g,tri)
 planes=defaultdict(dict)
 for g,tri in unique.values():
  n=tri[0][5:8];key=(*n,round(sum(a*b for a,b in zip(n,tri[0][2:5])),4))
  planes[key].setdefault(g,[]).extend(tri)
 ranks={}
 for plane,parts in planes.items():
  axis=max(range(3),key=lambda k:abs(plane[k]));axes=[k+2 for k in range(3)if k!=axis];done=[]
  for g,pts in parts.items():
   bounds=[(min(p[k]for p in pts),max(p[k]for p in pts))for k in axes]
   rank=max([r+1 for old,r in done if all(min(b,d)-max(a,c)>1e-5 for (a,b),(c,d)in zip(bounds,old))]+[0])
   ranks[(plane,g)]=rank;done.append((bounds,rank))
 for g,tri in unique.values():
  n=tri[0][5:8];key=(*n,round(sum(a*b for a,b in zip(n,tri[0][2:5])),4));bias=2*ranks[(key,g)]
  faces.append([(*p[:2],*[p[k+2]+n[k]*bias for k in range(3)],*p[5:])for p in tri])
 result=convert({('Tardis',str(path/'tardis_.png')):faces},False)
 result[2].update(sourceTriangles=len(records),duplicateTrianglesRemoved=len(records)-len(unique),separatedFacePlanes=sum(r>0 for r in ranks.values()),maxDepthBiasWorld=max(ranks.values())/8)
 return result
def convert(groups,rigged,shared_joints=True,vertex_transform=None,texture_sizes=None,bone_count=20):
 mesh=bytearray();parts=[];count=0;tiles=0;degenerate=0;inserted=0;vertices_shared={}
 edges,mismatched=edge_cuts(groups,texture_sizes)if rigged else({},0)
 if rigged:
  original=defaultdict(Counter)
  for tris in groups.values():
   for tri in tris:
    for p in tri:
     xyz=tuple(round(round(x,6))for x in p[2:5]);joint=max(range(bone_count),key=lambda j:round(p[8+j],6));original[xyz][joint]+=1
  vertices_shared={xyz:(xyz,max(v,key=lambda j:(v[j],-j)))for xyz,v in original.items()}
 def add(raw):
  mesh.extend(bytes(-len(mesh)%16));o=len(mesh);mesh.extend(raw);return o
 for (key,path),triangles in groups.items():
  size=(128,128)if key=='Head'else(32,32)if key in['Eye','Bowtie']else(64,64)
  size=tuple(n//32*31 for n in (texture_sizes or {}).get(key,size))
  image=Image.open(path).convert('RGBA').resize(size,Image.Resampling.LANCZOS);w,h=image.size
  for tx in range(0,w,31):
   for ty in range(0,h,31):
    clipped=[]
    for pts in triangles:
     # UV clamping prevents a single out-of-range coordinate inflating the mesh.
     pts=[(min(1,max(0,p[0])),min(1,max(0,p[1])),*p[2:])for p in pts]
     poly=clip(clip(clip(clip(pts,0,tx/w,True),0,(tx+31)/w,False),1,ty/h,True),1,(ty+31)/h,False)
     if rigged and len(poly)>=3:
      poly,n=stitch(poly,pts,edges);inserted+=n
      clipped.extend(triangulate(poly)if n else[(poly[0],poly[j],poly[j+1])for j in range(1,len(poly)-1)])
     else:
      for j in range(1,len(poly)-1):clipped.append((poly[0],poly[j],poly[j+1]))
    if rigged:
     clean=[]
     for tri in clipped:
      vs=[]
      for p in tri:
       key=tuple(round(round(x,6))for x in p[2:5]);joint=max(range(bone_count),key=lambda j:round(p[8+j],6))
       xyz,joint=vertices_shared.setdefault(key,(key,joint))if shared_joints else(key,joint)
       vs.append((*p[:2],*xyz,*p[5:8],*[int(j==joint)for j in range(bone_count)]))
      a,b,c=vs;u=[b[k]-a[k]for k in range(2,5)];v=[c[k]-a[k]for k in range(2,5)]
      cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
      if any(cross):clean.append(tuple(vs))
      else:degenerate+=1
     clipped=clean
    if not rigged:
     # Static Cubik faces generate coincident/zero-area corners at tile edges.
     # Weld at the precision actually stored in Vtx.
     welded=[]
     for tri in clipped:
      vs=[(round(v[0]*w*32)/(w*32),round(v[1]*h*32)/(h*32),
           *[round(x)for x in v[2:5]],*v[5:])for v in tri]
      a,b,c=vs;u=[b[i]-a[i]for i in range(2,5)];v=[c[i]-a[i]for i in range(2,5)]
      cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
      if any(cross):welded.append(tuple(vs))
     clipped=welded
    if not clipped:continue
    raw=[]
    for y in range(32):
     for x in range(32):
      r,g,b,a=image.getpixel((min(w-1,tx+x),min(h-1,ty+y)))
      # The Cubik source uses violet paint swatches. Convert only those material
      # swatches to police-box blue, retaining windows and the printed signs.
      if key=='Tardis'and r>g*1.12 and b>g*1.1:r,g,b=round(r*.4),round(g*.9),min(255,round(b*1.4))
      raw.append((r>>3)<<11|(g>>3)<<6|(b>>3)<<1|(a>=128))
    tex=add(pack('>1024H',*raw));tiles+=1
    cmds=[(0xe7000000,0),(0xe3001001,0),(0xd9f9c9ff,0),(0xd9ffffff,0x20000),(0xfa000000,0xffffffff),(0xfb000000,0xffffffff),(0xfc127fff,0xfffff239),(0xd7000002,0xffffffff),(0xfd100000,0x0b000000|tex),(0xe2001e01,0),(0xf5100000,0x07094250),(0xe6000000,0),(0xf3000000,0x073ff100),(0xe7000000,0),(0xf5101000,0x00094250),(0xf2000000,0x0007c07c)]
    if not rigged:cmds[3]=(0xd9ffffff,0x20400)
    for vertices,tris in batches(clipped):
     joints=[max(range(bone_count),key=lambda j:round(v[8+j],6))if rigged else 0 for v in vertices]
     order=sorted(range(len(vertices)),key=lambda j:joints[j]);remap={old:new for new,old in enumerate(order)}
     tris=[tuple(remap[k]for k in tri)for tri in tris];vertices=[vertices[k]for k in order];joints=[joints[k]for k in order]
     raw=bytearray()
     for vertex_index,v in enumerate(vertices):
      s,t,x,y,z,nx,ny,nz=v[:8]
      if vertex_transform is not None:
       (x,y,z),(nx,ny,nz)=vertex_transform(joints[vertex_index],(x,y,z),(nx,ny,nz))
      length=max(1e-6,(nx*nx+ny*ny+nz*nz)**.5)
      raw+=pack('>3hH2h4B',round(x),round(y),round(z),0,round((s*w-tx)*32),round((t*h-ty)*32),*[round(n/length*127)&255 for n in[nx,ny,nz]],255)
     vo=add(raw)
     if rigged:
      first=0
      while first<len(vertices):
       last=first+1
       while last<len(vertices)and joints[last]==joints[first]:last+=1
       cmds.extend([(0xda380000,0x0c000000+joints[first]*64),(0x01000000|(last-first)<<12|last<<1,0x0b000000|vo+first*16),(0xd8380002,64)]);first=last
     else:cmds.append((0x01000000|len(vertices)<<12|len(vertices)<<1,0x0b000000|vo))
     for j in range(0,len(tris),2):cmds.append((0x06000000|tri_bits(*tris[j]),tri_bits(*tris[j+1]))if j+1<len(tris)else(0x05000000|tri_bits(*tris[j]),0))
     count+=len(tris)
    cmds.append((0xdf000000,0));parts.append(add(b''.join(pack('>2I',*c)for c in cmds)))
 model=add(b''.join(pack('>2I',0xde000000,0x0b000000|o)for o in parts)+pack('>2I',0xdf000000,0))
 return mesh,model,dict(triangles=count,textureTiles=tiles,bytes=len(mesh),tileSpan=31,sharedEdgeTexels=1,degenerateTrianglesRemoved=degenerate,stitchedSourceEdges=mismatched,insertedBoundaryPoints=inserted)
