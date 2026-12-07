from pathlib import Path
from struct import pack
import xml.etree.ElementTree as ET
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
sys.path.insert(0,'/workspace/scratch/morpheel')
from build83 import batches,tri_bits
root=Path('/tmp/luigi-cap')
ns={'c':'http://www.collada.org/2005/11/COLLADASchema'}
tree=ET.parse(root/'assets/LuigiCap_UVfix.dae')
mesh=tree.find('.//c:mesh',ns)
arrays={}
for s in mesh.findall('c:source',ns):
 stride=int(s.find('c:technique_common/c:accessor',ns).attrib['stride'])
 nums=list(map(float,s.find('c:float_array',ns).text.split()))
 arrays[s.attrib['id']]=[nums[i:i+stride] for i in range(0,len(nums),stride)]
positions=next(a for n,a in arrays.items() if n.endswith('positions'))
uv=next(a for n,a in arrays.items() if n.endswith('map-0'))
normals=next(a for n,a in arrays.items() if n.endswith('normals'))
tri=mesh.find('c:triangles',ns)
inputs={i.attrib['semantic']:int(i.attrib['offset']) for i in tri.findall('c:input',ns)}
stride=max(inputs.values())+1
indices=list(map(int,tri.find('c:p',ns).text.split()))
points=[(indices[i+inputs['VERTEX']],indices[i+inputs['TEXCOORD']],indices[i+inputs['NORMAL']]) for i in range(0,len(indices),stride)]
faces=[tuple(points[i:i+3]) for i in range(0,len(points),3)]
data=bytearray()
def add(b):
 data.extend(bytes(-len(data)%16));o=len(data);data.extend(b);return o
img=np.array(Image.open(root/'assets/luigi_cap.png').convert('RGBA'))
empty=img[:,:,3]<128
near=distance_transform_edt(empty,return_distances=False,return_indices=True)
img[empty,:3]=img[near[0][empty],near[1][empty],:3]
tex=add(b''.join(pack('>H',(int(r)>>3)<<11|(int(g)>>3)<<6|(int(b)>>3)<<1|1) for row in img for r,g,b,a in row))
cmds=[(0xe7000000,0),(0xe3001001,0),(0xd9f9c9ff,0),(0xd9ffffff,0x00020000),(0xfa000000,0xffffffff),(0xfb000000,0xffffffff),
 (0xfc127fff,0xfffff239),(0xd7000002,0xffffffff),
 (0xfd100000,0x0b000000|tex),(0xe2001e01,0),(0xf9000000,0x80),
 (0xf5100000,0x07094250),(0xe6000000,0),(0xf3000000,0x073ff100),
 (0xe7000000,0),(0xf5101000,0x00094250),(0xf2000000,0x0007c07c)]
for vertices,triangles in batches(faces):
 raw=bytearray()
 for vi,ui,ni in vertices:
  x,y,z=positions[vi];s,t=uv[ui]
  nx,ny,nz=normals[ni];normal=np.array([ny/170,nz/170,-nx/215]);normal/=np.linalg.norm(normal)
  raw+=pack('>3hH2h4B',round(1550+y*170),round(70+z*170),round(-x*215),0,round((1-s)*1024),round((1-t)*1024),*(round(float(n)*127)&255 for n in normal),255)
 v=add(raw)
 cmds.append((0x01000000|len(vertices)<<12|len(vertices)<<1,0x0b000000|v))
 for i in range(0,len(triangles),2):
  bits=tri_bits(*triangles[i]);cmds.append((0x06000000|bits,tri_bits(*triangles[i+1])) if i+1<len(triangles) else (0x05000000|bits,0))
cmds.append((0xdf000000,0))
dl=add(b''.join(pack('>II',a,b) for a,b in cmds))
(root/'mesh.bin').write_bytes(data);(root/'info.bin').write_bytes(pack('>4I',dl,0,0,0))
print('Cap triangles',len(faces),'bytes',len(data),'display list',hex(dl))
