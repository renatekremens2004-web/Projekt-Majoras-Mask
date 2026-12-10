"""Bake the supplied spider, including its original evaluated leg animation."""
from pathlib import Path
from struct import pack
import json,sys
import numpy as np
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'doctor'));import mesh
root,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
s=json.loads((root/'source.json').read_text());bones=len(s['bones']);poses=np.array(s['poses']);c=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])
# Remove the demo's global body orientation at every frame, retaining the relative leg/IK gait.
mat=np.array([c@np.linalg.inv(pose[0])@pose@c.T for pose in poses])
first=[]
for _,face in s['triangles']:
 for p,n,uv,w in face:
  j=int(np.argmax(w));first.append((mat[0,j]@c@np.r_[p,1])[:3])
first=np.array(first);scale=110/np.ptp(first[:,[0,2]],axis=0).max()*16
floor=first[:,1].min();shift=np.eye(4);shift[1,3]=-floor
for f in range(len(mat)):
 # Remove the demonstration's travel, retaining the supplied leg/bobbing motion.
 delta=mat[f,0,:3,3]-mat[0,0,:3,3]
 mat[f,:,:3,3]-=delta*np.array([1,0,1])
mat=shift@mat
faces=[]
for _,face in s['triangles']:
 corners=[]
 for p,n,uv,w in face:
  xyz=(c@np.r_[p,1])[:3]*scale;norm=(c@np.r_[n,0])[:3];j=int(np.argmax(w))
  corners.append((uv[0],1-uv[1],*xyz,*norm,*[int(k==j)for k in range(bones)]))
 faces.append(corners)
data,display,report=mesh.convert({('Head',str(root/'model/spider.png')):faces},True,bone_count=bones,texture_sizes={'Head':(63,63)})
keys={};indices=[];pool=bytearray()
for pose in mat:
 for m in pose:
  block=bytearray()
  for col in range(4):
   for row in range(3):
    v=m[row,col]*(scale if col==3 else 1);q=round(v*(4 if col==3 else 1024))*(4 if col==3 else 16)
    assert -32768<=q<32768,(col,row,q);block+=pack('>h',q)
  block=bytes(block)
  if block not in keys:keys[block]=len(keys);pool.extend(block)
  indices.append(keys[block])
rig=(len(data)+15)&~15;data.extend(bytes(rig-len(data)));data.extend(pack('>'+str(len(indices))+'H',*indices));po=(len(data)+15)&~15;data.extend(bytes(po-len(data)));data.extend(pool)
report.update(display=display,rig=rig,pool=po,bones=bones,frames=len(mat),sourceTriangles=len(faces),sourceFrameIndices=s.get('sourceFrameIndices',list(range(0,251,5))if len(mat)==51 else list(range(len(mat)))),sourceAnimation=s.get('action','original supplied clip'),uniqueMatrices=len(keys),worldLegspan=110)
(out/'mesh.bin').write_bytes(data);(out/'mesh.json').write_text(json.dumps(report,indent=2));print(report)
