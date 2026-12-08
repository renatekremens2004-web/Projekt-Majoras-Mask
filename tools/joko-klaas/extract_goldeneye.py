"""Extract GoldenEye USA's guard hierarchy and idle/walk motion for the supplied tuxedo OBJ.
No ROM data is downloaded. The output contains only the converted model animation assets.
"""
from pathlib import Path
from struct import *
import argparse,json,zlib,hashlib
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation,Slerp
ap=argparse.ArgumentParser();ap.add_argument('rom',type=Path);ap.add_argument('obj',type=Path);ap.add_argument('--output',type=Path,default=Path(__file__).resolve().parent);args=ap.parse_args()
ROOT=args.output;ROOT.mkdir(parents=True,exist_ok=True);MODEL=args.obj
rom=args.rom.read_bytes()
assert hashlib.sha256(rom).hexdigest()=='2cdcec8a9f0cb6e36337f3ee39d8ad105dc8afa6ba1c02d466e8f5b771f9a162','Expected GoldenEye 007 USA, big endian'
body=zlib.decompress(rom[7382992+2:7382992+11920],-15);b=body;nodes={}
def node(p):
 if not p or p in nodes:return
 assert 0<=p<len(b)-24
 op,data,parent,nxt,prev,child=unpack_from('>H2x5I',b,p)
 item={'offset':p,'opcode':op,'data':data&0xffffff,'parent':parent&0xffffff,'next':nxt&0xffffff,'child':child&0xffffff};nodes[p]=item
 if op&255==2:
  d=data&0xffffff;item.update(origin=unpack_from('>3f',b,d),joint=unpack_from('>H',b,d+12)[0],matrices=unpack_from('>3h',b,d+14))
 node(nxt&0xffffff);node(child&0xffffff)
node(7*4+13*12)
# Fifteen rotational joints plus the root position joint; five additional seam matrices.

meta=rom[2681216:2681216+59360]
clips={}
for name,off in [('idle',0x8194),('walk',0x8204)]:
 addr,n,width,flag,desc,rootbits,framebits,stream=unpack_from('>IHBBIHHI',meta,off)
 raw=rom[1198784+addr:1198784+addr+n*(framebits//8)]
 angles=np.empty((n,16,3));angles[:,0]=0
 for f in range(n):
  bits=int.from_bytes(raw[f*68:(f+1)*68],'big')
  for j in range(1,16):
   for k in range(3):angles[f,j,k]=((bits>>(framebits-((j-1)*3+k+1)*width))&((1<<width)-1))*2*np.pi/(1<<width)
 clips[name]=angles

def poses(angles):
 mats={184:np.eye(4)};out={};joint={}
 for key,node in nodes.items():
  if 'joint' not in node:continue
  parent=node['parent']
  while parent not in mats:parent=nodes[parent]['parent']
  j=node['joint'];rot=Rotation.from_euler('xyz',angles[j]);local=np.eye(4);local[:3,:3]=rot.as_matrix();local[:3,3]=node['origin'];world=mats[parent]@local;mats[key]=world;out[node['matrices'][0]]=world;joint[j]=world
  if node['matrices'][1]>=0:
   local[:3,:3]=Rotation.from_rotvec(rot.as_rotvec()*.5).as_matrix();out[node['matrices'][1]]=mats[parent]@local
 return out,joint

points=[];weights=[]
m,_=poses(clips['idle'][0])
for node in nodes.values():
 if node['opcode']&255!=24:continue
 dl,sec,vptr,n=unpack_from('>3Ih',body,node['data']);dl&=0xffffff;vp=vptr&0xffffff;mi=None
 for off in range(dl,len(body),8):
  a,b=unpack_from('>2I',body,off);op=a>>24
  if op==0xb8:break
  if op==1:mi=(b&0xffffff)//64
  if op==4:
   count=(a&65535)//16;start=vp+(b&0xffffff)
   assert mi in m,(node,mi)
   for pos in range(start,start+count*16,16):
    v=np.array([*unpack_from('>3h',body,pos),1]);points.append((m[mi]@v)[:3]);weights.append(mi)
points=np.array(points);weights=np.array(weights);vs=np.array([list(map(float,l.split()[1:4]))for l in MODEL.read_text().splitlines()if l.startswith('v ')])
# Head is a separate GE object. Match body only.
obj=vs[vs[:,1]<1.63];tree=cKDTree(obj)
# fixed GE unit scale then iterative rigid fit to exported geometry
from scipy.spatial.transform import Rotation
p=points*.001;R=np.eye(3);T=np.array([-.04,1.086,-.12])
for i in range(25):
 q=p@R.T+T;dist,idx=tree.query(q);good=dist<.12
 x=p[good];y=obj[idx[good]];xm=x.mean(0);ym=y.mean(0);u,s,vt=np.linalg.svd((x-xm).T@(y-ym));R=vt.T@u.T;T=ym-R@xm
q=p@R.T+T;dist,idx=tree.query(q);print('ICP median,max',np.median(dist),max(dist),'R',R,'T',T)
np.savez(ROOT/'native-body-bind.npz',points=points,matrices=weights,aligned=q,R=R,T=T)
# Find each exported body vertex's nearest source geometry after original posed matrices.
d,ii=cKDTree(q).query(vs);print('body nearest',np.percentile(d[vs[:,1]<1.63],[0,25,50,75,90,100]))
print('joint origins',[(i,np.round((R@v[:3,3])*.001+T,3).tolist())for i,v in poses(clips['idle'][0])[1].items()])

bind=np.load(ROOT/'native-body-bind.npz');R=bind['R'];T=bind['T'];points=bind['aligned'];mi=bind['matrices']
vs=np.array([list(map(float,l.split()[1:4]))for l in MODEL.read_text().splitlines()if l.startswith('v ')])
d,idx=cKDTree(points).query(vs);weights=mi[idx];weights[vs[:,1]>=1.63]=0
G=np.eye(4);G[:3,:3]=R*.001;G[:3,3]=T
S=np.eye(4);S[:3,:3]*=65/1.848764*16;S[:3,3]=np.array([.04,.004316,.12])*65/1.848764*16
base,_=poses(clips['idle'][0]);base={i:G@m for i,m in base.items()};inverses={i:np.linalg.inv(m)for i,m in base.items()};binary=bytearray();report={}
for name,count in [('idle',48),('walk',24)]:
 src=clips[name];q=np.arange(len(src)+1);loop=np.concatenate([src,src[:1]],axis=0);times=np.arange(count)*len(src)/count
 interpolated=np.zeros((count,16,3))
 for j in range(1,16):interpolated[:,j]=Slerp(q,Rotation.from_euler('xyz',loop[:,j]))(times).as_euler('xyz')
 for ang in interpolated:
  mats,_=poses(ang);delta={i:G@m@inverses[i] for i,m in mats.items()}
  # Ground each pose using the same mesh vertices, so shoes never drift beneath the floor.
  moved=np.array([(delta[int(w)]@np.r_[v,1])[:3]for v,w in zip(vs,weights)])
  ground=vs[:,1].min()-moved[:,1].min()
  for i in range(21):
   D=delta.get(i,np.eye(4)).copy();D[1,3]+=ground;D=S@D@np.linalg.inv(S)
   fixed=np.round(D.T.reshape(-1)*65536).astype(np.int64);assert np.max(np.abs(fixed))<2**31
   binary.extend(pack('>16H16H',*((fixed>>16)&65535),*(fixed&65535)))
 report[name]=count
from golf_pose import build_golf_poses
converted=build_golf_poses(binary)
(ROOT/'rig-matrices.bin').write_bytes(converted)
report.update(golf_transition=8,golf_held=48)
(ROOT/'vertex-joints.json').write_text(json.dumps(weights.tolist()))
(ROOT/'rig-report.json').write_text(json.dumps({'body_vertices':int(sum(vs[:,1]<1.63)),'max_matching_error':float(max(d[vs[:,1]<1.63])),'joints':16,'matrices':21,'frames':report,'base_matrix_bytes':len(binary),'matrix_bytes':len(converted)},indent=2))
print((ROOT/'rig-report.json').read_text())
