from pathlib import Path
from struct import pack
from collections import defaultdict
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
def doctor(root):
 data=json.loads((root/'doctor-geometry.json').read_text());groups=defaultdict(list)
 for mat,pts in data['triangles']:
  path=Path(data['textures'][mat]);path=path if path.is_absolute()else root/path
  groups[(mat,str(path))].append([tuple(p[:8]+[int(j==p[8])for j in range(20)])for p in pts])
 return convert(groups,True)
def tardis(root):
 path=root/'tardis/model';v=[];uv=[];norm=[];faces=[]
 for l in (path/'tardis.obj').read_text().splitlines():
  p=l.split()
  if not p:continue
  if p[0]=='v':v.append(tuple(map(float,p[1:4])))
  elif p[0]=='vt':uv.append(tuple(map(float,p[1:3])))
  elif p[0]=='vn':norm.append(tuple(map(float,p[1:4])))
  elif p[0]=='f':
   ind=[tuple(int(t)-1 for t in s.split('/'))for s in p[1:]]
   for j in range(1,len(ind)-1):
    corners=[]
    for vi,ti,ni in[ind[0],ind[j],ind[j+1]]:
     x,y,z=v[vi];s,t=uv[ti];nx,ny,nz=norm[ni]
     corners.append((s,1-t,(x+8)*110/28*16,y*110/28*16,(z+8)*110/28*16,nx,ny,nz))
    faces.append(corners)
 return convert({('Tardis',str(path/'tardis_.png')):faces},False)
def convert(groups,rigged):
 mesh=bytearray();parts=[];count=0;tiles=0
 def add(raw):
  mesh.extend(bytes(-len(mesh)%16));o=len(mesh);mesh.extend(raw);return o
 for (key,path),triangles in groups.items():
  size=(128,128)if key=='Head'else(32,32)if key in['Eye','Bowtie']else(64,64)
  image=Image.open(path).convert('RGBA').resize(size,Image.Resampling.LANCZOS);w,h=image.size
  for tx in range(0,w,32):
   for ty in range(0,h,32):
    clipped=[]
    for pts in triangles:
     # UV clamping prevents a single out-of-range coordinate inflating the mesh.
     pts=[(min(1,max(0,p[0])),min(1,max(0,p[1])),*p[2:])for p in pts]
     poly=clip(clip(clip(clip(pts,0,tx/w,True),0,(tx+32)/w,False),1,ty/h,True),1,(ty+32)/h,False)
     for j in range(1,len(poly)-1):clipped.append((poly[0],poly[j],poly[j+1]))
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
    for vertices,tris in batches(clipped):
     joints=[max(range(20),key=lambda j:v[8+j])if rigged else 0 for v in vertices]
     order=sorted(range(len(vertices)),key=lambda j:joints[j]);remap={old:new for new,old in enumerate(order)}
     tris=[tuple(remap[k]for k in tri)for tri in tris];vertices=[vertices[k]for k in order];joints=[joints[k]for k in order]
     raw=bytearray()
     for v in vertices:
      s,t,x,y,z,nx,ny,nz=v[:8];length=max(1e-6,(nx*nx+ny*ny+nz*nz)**.5)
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
 return mesh,model,dict(triangles=count,textureTiles=tiles,bytes=len(mesh))
