"""Convert the supplied low-poly top hat into Link's native Truth-mask bank."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys
import numpy as np
import xml.etree.ElementTree as E
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'doctor'));import mesh
NS={'c':'http://www.collada.org/2005/11/COLLADASchema'}
def geometry(path):
 r=E.parse(path).getroot();m=r.find('.//c:mesh',NS);arrays={}
 for source in m.findall('c:source',NS):
  a=source.find('c:float_array',NS);stride=int(source.find('c:technique_common/c:accessor',NS).attrib['stride']);arrays[source.attrib['id']]=np.fromstring(a.text,sep=' ').reshape(-1,stride)
 vertex=m.find('c:vertices/c:input',NS).attrib['source'][1:];faces=[]
 for poly in m.findall('c:polylist',NS):
  inputs={i.attrib['semantic']:(int(i.attrib['offset']),i.attrib['source'][1:])for i in poly.findall('c:input',NS)}
  stride=max(i[0]for i in inputs.values())+1;records=np.fromstring(poly.find('c:p',NS).text,sep=' ',dtype=int).reshape(-1,stride);at=0
  for n in map(int,poly.find('c:vcount',NS).text.split()):
   corners=[]
   for row in records[at:at+n]:
    p=arrays[vertex][row[inputs['VERTEX'][0]]];normal=arrays[inputs['NORMAL'][1]][row[inputs['NORMAL'][0]]];uv=arrays[inputs['TEXCOORD'][1]][row[inputs['TEXCOORD'][0]]];corners.append((p,normal,uv))
   for j in range(1,n-1):faces.append([corners[0],corners[j],corners[j+1]])
   at+=n
 return faces

def bake(root):
 faces=geometry(root/'model/model.dae');triangles=[]
 for f in faces:
  corners=[]
  for p,n,uv in f:
   x,y,z=p;nx,ny,nz=n
   corners.append((uv[0],1-uv[1],z*650+200,-(y+1)*650-750,x*650,nz,-ny,nx))
  triangles.append(corners)
 data,display,report=mesh.convert({('Eye',str(root/'model/textures/lambert1_albedo.jpg')):triangles},False)
 base=0x1b0;visited=set()
 def fix(at):
  while at not in visited:
   visited.add(at);a,b=u('>2I',data,at)
   if a>>24==0xde:fix(b&0xffffff)
   if a>>24 in (0x01,0xfd,0xde) and b>>24==0x0b:pack_into('>I',data,at+4,0x0a000000|((b&0xffffff)+base))
   if a>>24==0xdf:break
   at+=8
 fix(display)
 out=bytearray(base);pack_into('>4I',out,0x1a0,0xde000000,0x0a000000|base+display,0xdf000000,0);out.extend(data)
 assert len(out)<=0x3800,(len(out),report)
 return out,report
if __name__=='__main__':
 data,report=bake(Path(sys.argv[1]));Path(sys.argv[2]).write_bytes(data);print(len(data),report)
