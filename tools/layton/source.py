"""Read supplied COLLADA model and Level-5 XMTN2 source animation tracks."""
from pathlib import Path
from struct import unpack_from as u
import xml.etree.ElementTree as E
import numpy as np
import zlib
from scipy.spatial.transform import Rotation,Slerp
from archives import decompress

NS={'c':'http://www.collada.org/2005/11/COLLADASchema'}
def read_model(path):
 r=E.parse(path).getroot()
 joints=r.findall('.//c:node[@type="JOINT"]',NS)
 names=[n.attrib['sid'] for n in joints];parents={c:p for p in r.iter() for c in p}
 parent_ids=[joints.index(parents[n]) if parents.get(n) in joints else -1 for n in joints]
 local=[np.fromstring(n.find('c:matrix',NS).text,sep=' ').reshape(4,4)for n in joints]
 world=[]
 for i,m in enumerate(local):world.append((world[parent_ids[i]] if parent_ids[i]>=0 else np.eye(4))@m)
 def arrays(el):
  out={}
  for s in el.findall('c:source',NS):
   a=s.find('c:float_array',NS);acc=s.find('c:technique_common/c:accessor',NS)
   out[s.attrib['id']]=np.fromstring(a.text,sep=' ').reshape(-1,int(acc.attrib['stride'])) if a is not None else s.find('c:Name_array',NS).text.split()
  return out
 skins={};inv=None
 for skin in r.findall('.//c:skin',NS):
  a=arrays(skin);js=skin.find('c:joints',NS)
  refs={v.attrib['semantic']:v.attrib['source'][1:]for v in js};jn=a[refs['JOINT']];inv0=a[refs['INV_BIND_MATRIX']].reshape(-1,4,4)
  if inv is None:inv=np.array([inv0[jn.index(n)] for n in names])
  weights=skin.find('c:vertex_weights',NS);inp={v.attrib['semantic']:(int(v.attrib['offset']),v.attrib['source'][1:])for v in weights.findall('c:input',NS)}
  counts=list(map(int,weights.find('c:vcount',NS).text.split()));vs=list(map(int,weights.find('c:v',NS).text.split()));stride=len(inp);at=0;ws=[]
  for n in counts:
   w=np.zeros(len(names))
   for _ in range(n):
    joint=jn[vs[at+inp['JOINT'][0]]];weight=a[inp['WEIGHT'][1]][vs[at+inp['WEIGHT'][0]]][0];w[names.index(joint)]+=weight;at+=stride
   ws.append(w)
  skins[skin.attrib['source'][1:]]=ws
 faces=[]
 for geom in r.findall('.//c:geometry',NS):
  m=geom.find('c:mesh',NS);a=arrays(m);vertex=m.find('c:vertices/c:input',NS).attrib['source'][1:]
  for tri in m.findall('c:triangles',NS):
   inp={v.attrib['semantic']:(int(v.attrib['offset']),v.attrib['source'][1:])for v in tri.findall('c:input',NS)};stride=max(v[0]for v in inp.values())+1
   values=np.fromstring(tri.find('c:p',NS).text,sep=' ',dtype=int).reshape(-1,3,stride)
   for face in values:
    corners=[]
    for row in face:
     vi=row[inp['VERTEX'][0]];pos=a[vertex][vi];normal=a[inp['NORMAL'][1]][row[inp['NORMAL'][0]]];uv=a[inp['TEXCOORD'][1]][row[inp['TEXCOORD'][0]]]
     corners.append((pos,normal,uv,skins[geom.attrib['id']][vi]))
    faces.append((tri.attrib['material'],corners))
 return names,parent_ids,local,np.array(world),inv,faces

def animation(path):
 d=path.read_bytes();counts=u('<4I',d,20);raw=decompress(d[u('<I',d,16)[0]:]);h,t,b=u('<3I',raw);hashes=u('<'+str((t-h)//4)+'I',raw,h);tracks={};offset=0
 for i,count in enumerate(counts):
  if not count:continue
  desc=u('<H',raw,t+i*2)[0];kind,dtype,_,components,start,end=u('<4B2h',raw,desc)
  for j in range(offset,offset+count):
   flags,frames,data=u('<3I',raw,b+j*16);index,num=u('<2H',raw,flags);num&=8191
   times=np.array(u('<'+str(num)+'h',raw,frames));fmt='h' if dtype==1 else 'f' if dtype in (2,3) else 'B';size={'h':2,'f':4,'B':1}[fmt]
   vals=np.array(u('<'+str(num*components)+fmt,raw,data)).reshape(num,components)
   if dtype==1:vals=vals/32767
   tracks[kind,hashes[index]]=(times,vals)
  offset+=count
 return tracks

def poses(model,tracks,frames):
 names,parents,local,world,inv,_=model
 output=[]
 for frame in frames:
  mats=[]
  for i,name in enumerate(names):
   crc=zlib.crc32(name.encode());m=local[i].copy()
   for kind in (1,2,3):
    if (kind,crc) not in tracks:continue
    times,vs=tracks[kind,crc]
    f=max(times[0],min(times[-1],frame))
    if kind==2:
     rot=Rotation.from_quat(vs)
     v=rot[0] if len(times)==1 else Slerp(times,rot)([f])[0]
     m[:3,:3]=v.as_matrix()
    else:
     v=np.array([np.interp(f,times,vs[:,k])for k in range(vs.shape[1])])
     if kind==1:m[:3,3]=v
     elif kind==3:m[:3,:3]=m[:3,:3]@np.diag(v)
   mats.append((mats[parents[i]]if parents[i]>=0 else np.eye(4))@m)
  output.append(np.array(mats)@inv)
 return np.array(output)
