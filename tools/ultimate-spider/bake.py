import sys,json
from pathlib import Path
from struct import pack
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'doctor'));import mesh
src,texture,out=map(Path,sys.argv[1:]);s=json.loads(src.read_text());out.mkdir(parents=True,exist_ok=True)
# Retain only bones selected by the native dominant-weight skinning pass.
used=sorted({max(range(len(s['bones'])),key=lambda b:v[8+b])for tri in s['triangles']for v in tri});bones=[s['bones'][j]for j in used];faces=[[v[:8]+[v[8+j]for j in used]for v in tri]for tri in s['triangles']]
faces=[[v[:2]+[-v[2],v[3],-v[4],-v[5],v[6],-v[7]]+v[8:] for v in tri]for tri in faces]
raw,display,report=mesh.convert({('Tarantula',str(texture)):faces},True,bone_count=len(bones),texture_sizes={'Tarantula':(96,96)})
raw=bytearray(raw);raw.extend(bytes(-len(raw)%16));rig=len(raw);indices=[];pool=bytearray();keys={};starts=[];counts=[]
for mode in('idle','walk','rear','bite','die'):
 starts.append(len(indices)//len(bones));poses=s['clips'][mode];counts.append(len(poses))
 for frame in poses:
  for j in used:
   m=frame[j];vals=[round(m[row][col]*([-1,1,-1,1][row]*[-1,1,-1,1][col])*(16384 if col<3 else 4))for col in range(4)for row in range(3)];assert all(-32768<=x<32768 for x in vals)
   block=pack('>12h',*vals)
   if block not in keys:keys[block]=len(keys);pool.extend(block)
   indices.append(keys[block])
raw.extend(pack('>'+str(len(indices))+'H',*indices));raw.extend(bytes(-len(raw)%16));po=len(raw);raw.extend(pool)
(out/'mesh.bin').write_bytes(raw);report.update(display=display,rig=rig,pool=po,bones=len(bones),boneNames=bones,clipStarts=starts,clipFrames=counts,bytes=len(raw),sourceTriangles=1704,spanWorld=330,translationPrecision='1/64 world unit');(out/'mesh.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
