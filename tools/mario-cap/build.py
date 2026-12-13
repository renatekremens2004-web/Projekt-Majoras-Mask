"""Attach the supplied DS cap to Barten's existing animated head limb."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,hashlib,xml.etree.ElementTree as ET
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor'),str(T/'doctor')]
from build_native import Builder,append,romio
from reader import place
import mesh
src,assets,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
x=ET.parse(assets/'MarioCap_UVfix.dae');ns={'c':'http://www.collada.org/2005/11/COLLADASchema'};g=x.find('.//c:geometry/c:mesh',ns);sources={}
for node in g.findall('c:source',ns):
 a=node.find('c:float_array',ns);stride=int(node.find('.//c:accessor',ns).get('stride'));v=list(map(float,a.text.split()));sources[node.get('id')]=[v[i:i+stride]for i in range(0,len(v),stride)]
vertices=g.find('c:vertices/c:input',ns).get('source')[1:];tr=g.find('c:triangles',ns);inputs={n.get('semantic'):(int(n.get('offset')),n.get('source')[1:])for n in tr.findall('c:input',ns)};indices=list(map(int,tr.find('c:p',ns).text.split()));stride=max(v[0]for v in inputs.values())+1;corners=[]
for i in range(0,len(indices),stride):
 pos=sources[vertices][indices[i+inputs['VERTEX'][0]]];normal=sources[inputs['NORMAL'][1]][indices[i+inputs['NORMAL'][0]]];uv=sources[inputs['TEXCOORD'][1]][indices[i+inputs['TEXCOORD'][0]]];x,y,z=pos;nx,ny,nz=normal
 corners.append((uv[0],1-uv[1],1200+y*165,230+z*165,x*165,ny,nz,nx))
triangles=[corners[i:i+3]for i in range(0,len(corners),3)];data,dl,report=mesh.convert({('Eye',str(assets/'mario_cap.png')):triangles},False,texture_sizes={'Eye':(32,32)})
b=Builder(src.read_bytes());entry=0x11d420+0x13*8;vr=u('>2I',b.code,entry);slot=next(i for i,e in enumerate(b.r.entries)if e[:2]==vr);obj=bytearray(b.r.read(slot));assert u('>I',obj,0x7ea8+8)[0]==0x06005178;start=(len(obj)+15)&~15;visited=set()
def relocate(at):
 if at in visited:return
 visited.add(at)
 while True:
  a,z=u('>2I',data,at)
  if a>>24==0xde and z>>24==0xb:relocate(z&0xffffff)
  if a>>24 in(0xde,0xfd,1)and z>>24==0xb:pack_into('>I',data,at+4,0x06000000|start+(z&0xffffff))
  at+=8
  if a>>24==0xdf:break
relocate(dl);assert append(obj,data,16)==start;wrapper=append(obj,pack('>6I',0xde000000,0x06005178,0xde000000,0x06000000|start+dl,0xdf000000,0),16);pack_into('>I',obj,0x7ea8+8,0x06000000|wrapper);new=place(b,slot,obj);pack_into('>2I',b.code,entry,*new);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data)
report.update(sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),targetSHA256=hashlib.sha256(b.r.data).hexdigest(),object=0x13,dma=slot,headLimb=0x7ea8,headWrapper=wrapper,originalHeadDisplay=0x5178,capDisplay=start+dl,addedBytes=len(obj)-34496,headAnimationRetained=True);(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
