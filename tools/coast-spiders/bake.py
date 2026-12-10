"""Convert supplied spider meshes and original bone clips to native MM skin display lists."""
from pathlib import Path
import sys,json,numpy as np
from struct import pack
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'doctor'));import mesh
root,out=map(Path,sys.argv[1:]);s=json.loads((root/'source.json').read_text());out.mkdir(parents=True,exist_ok=True);bones=len(s['bones']);poses=np.array(s['poses']);c=np.eye(4) if root.name=='granny' else np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])
# Granny's imported coordinates use Y up. Anaconda faces +X; normalize forward to +Z.
if root.name=='anaconda':c=np.array([[0,0,-1,0],[0,1,0,0],[1,0,0,0],[0,0,0,1.]])@c

points=[]
for mat,face in s['triangles']:
 for p,n,uv,w in face:points.append((c@poses[0,np.argmax(w)]@np.r_[p,1])[:3])
points=np.array(points);legspan=130 if root.name!='spider'else 145;scale=legspan*16/np.ptp(points[:,[0,2]],axis=0).max();shift=np.eye(4);shift[:3,3]=[-(points[:,0].min()+points[:,0].max())/2,-points[:,1].min(),-(points[:,2].min()+points[:,2].max())/2];N=np.diag([scale,scale,scale,1])@shift@c;mat=N@poses@np.linalg.inv(N)
# Remove original clip's horizontal travel; keep leg motion, pitch and body bob.
for frame in range(len(mat)):mat[frame,:,:3,3]-=(mat[frame,0,:3,3]-mat[0,0,:3,3])*np.array([1,0,1])
groups={};sizes={}
for name,face in s['triangles']:
 corners=[]
 for p,n,uv,w in face:
  xyz=(N@np.r_[p,1])[:3];norm=(c@np.r_[n,0])[:3];j=int(np.argmax(w));corners.append((uv[0],1-uv[1],*xyz,*norm,*[int(k==j)for k in range(bones)]))
 groups.setdefault((name,s['materials'][name]),[]).append(corners);sizes[name]=(63,63)
data,display,report=mesh.convert(groups,True,bone_count=bones,texture_sizes=sizes);keys={};indices=[];pool=bytearray()
for pose in mat:
 for m in pose:
  block=bytearray()
  for col in range(4):
   for row in range(3):
    v=m[row,col];q=round(v*(4 if col==3 else 1024))*(4 if col==3 else 16);assert -32768<=q<32768,(root.name,col,row,q);block+=pack('>h',q)
  block=bytes(block)
  if block not in keys:keys[block]=len(keys);pool.extend(block)
  indices.append(keys[block])
rig=(len(data)+15)&~15;data.extend(bytes(rig-len(data)));data.extend(pack('>'+str(len(indices))+'H',*indices));po=(len(data)+15)&~15;data.extend(bytes(po-len(data)));data.extend(pool)
report.update(display=display,rig=rig,pool=po,bones=bones,frames=len(mat),sourceTriangles=len(s['triangles']),sourceAnimation=s['action'],uniqueMatrices=len(keys),worldLegspan=legspan)
(out/'mesh.bin').write_bytes(data);(out/'mesh.json').write_text(json.dumps(report,indent=2));print(root.name,report)
