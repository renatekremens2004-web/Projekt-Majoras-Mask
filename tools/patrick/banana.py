"""Read the supplied COLLADA polylist and its original texture, without substituting geometry."""
from pathlib import Path
import xml.etree.ElementTree as E
import numpy as np,json,sys,shutil
src,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);N={'c':'http://www.collada.org/2005/11/COLLADASchema'};r=E.parse(src).getroot();m=r.find('.//c:mesh',N);sources={}
for s in m.findall('c:source',N):
 a=s.find('c:float_array',N);acc=s.find('c:technique_common/c:accessor',N);sources[s.attrib['id']]=np.fromstring(a.text,sep=' ').reshape(-1,int(acc.attrib['stride']))
vp=m.find('c:vertices/c:input',N).attrib['source'][1:];v=sources[vp];center=(v.min(0)+v.max(0))/2;center[2]=v[:,2].min();scale=14/np.ptp(v[:,2]);tris=[]
for poly in m.findall('c:polylist',N):
 inp={x.attrib['semantic']:(int(x.attrib['offset']),x.attrib['source'][1:])for x in poly.findall('c:input',N)};stride=max(k[0]for k in inp.values())+1;data=np.fromstring(poly.find('c:p',N).text,sep=' ',dtype=int).reshape(-1,stride);counts=map(int,poly.find('c:vcount',N).text.split());at=0
 for count in counts:
  corners=[]
  for row in data[at:at+count]:
   p=(v[row[inp['VERTEX'][0]]]-center)*scale;n=sources[inp['NORMAL'][1]][row[inp['NORMAL'][0]]];uv=sources[inp['TEXCOORD'][1]][row[inp['TEXCOORD'][0]]];corners.append([float(uv[0]),float(1-uv[1]),float(p[0]*16),float(p[2]*16),float(-p[1]*16),float(n[0]),float(n[2]),float(-n[1])])
  at+=count
  tris.extend([[corners[0],corners[j],corners[j+1]]for j in range(1,count-1)])
shutil.copy2(src.parent/'BanPeel.png',out/'Banana.png');(out/'Banana.json').write_text(json.dumps({'parts':[{'texture':'Banana.png','triangles':tris}],'heightWorld':14,'source':src.name}));print('original banana triangles',len(tris))
