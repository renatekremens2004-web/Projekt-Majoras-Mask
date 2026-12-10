from pathlib import Path
import sys,json
import numpy as np
from struct import pack
from source import read_model,animation,poses
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'doctor'));import mesh
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
m=read_model(root/'model/Layton/model.dae');tracks=animation(root/'c101/000.mtn2')
height=max(v[0][1] for _,f in m[-1]for v in f);scale=70/height*16
names=m[0];groups={}
for mat,face in m[-1]:
 path=root/'model/Layton'/('71D374B2.png' if mat.endswith('02') else 'c101_01.png')
 corners=[]
 for xyz,n,uv,w in face:
  # Native flex-style skinning: use the dominant original source influence.
  j=int(np.argmax(w));corners.append((uv[0],1-uv[1],*(xyz*scale),*n,*[int(k==j)for k in range(len(names))]))
 groups.setdefault(('Head',str(path)),[]).append(corners)
data,display,report=mesh.convert(groups,True,bone_count=len(names))
frames=list(range(37,80,2))*3+list(range(225,277,2))
matrices=poses(m,tracks,frames);packed=bytearray()
for pose in matrices:
 for matrix in pose:
  matrix=matrix.copy();matrix[:3,3]*=scale
  for col in range(4):
   for row in range(3):packed+=pack('>h',round(matrix[row,col]*(1024 if col<3 else 4))*(16 if col<3 else 4))
keys={};indices=[];pool=bytearray()
for at in range(0,len(packed),24):
 block=bytes(packed[at:at+24])
 if block not in keys:keys[block]=len(keys);pool.extend(block)
 indices.append(keys[block])
rig=(len(data)+15)&~15;data.extend(bytes(rig-len(data)));data.extend(pack('>'+str(len(indices))+'H',*indices))
pool_offset=(len(data)+15)&~15;data.extend(bytes(pool_offset-len(data)));data.extend(pool)
(out/'mesh.bin').write_bytes(data)
report.update(display=display,rig=rig,pool=pool_offset,uniqueMatrices=len(keys),bones=len(names),frames=len(frames),sourceTriangles=len(m[-1]),sourceFrameIndices=frames)
(out/'mesh.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items()if k!='sourceFrameIndices'})
