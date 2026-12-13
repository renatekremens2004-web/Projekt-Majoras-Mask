"""Compile the 202 original Mario Party Wario triangles and their own joints."""
from pathlib import Path
import sys,json,math
from struct import pack
from collections import defaultdict
import numpy as np
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'doctor')];import mesh
O=Path(sys.argv[1]);d=json.load(open(O/'geometry.json'));groups=defaultdict(list);scale=70/(d['bounds'][1][1]-d['bounds'][1][0]);base=d['bounds'][1][0];count=len(d['bones']);sizes={}
for t in d['triangles']:
 tex=t['texture'];key='Body'if tex.startswith('texture-')else'Eye';sizes[key]=(64,64)if key=='Body'else(32,32);tri=[]
 for p in t['triangle']:
  w=[int(j==p[8])for j in range(count)];tri.append([*p[:2],p[2]*scale*16,(p[3]-base)*scale*16,p[4]*scale*16,*p[5:8],*w])
 groups[(key,str(O/tex))].append(tri)
raw,display,report=mesh.convert(groups,True,shared_joints=False,bone_count=count,texture_sizes=sizes);poses=[]
for f in range(30):
 wave=math.sin(f*math.tau/30)
 for j,b in enumerate(d['bones']):
  pivot=np.array(b['matrix'])[:3,3];pivot=(pivot-np.array([0,base,0]))*scale*16;angle=(.045 if j==1 else .018)*wave;c,s=math.cos(angle),math.sin(angle);m=np.eye(4);m[:3,:3]=np.array([[c,0,s],[0,1,0],[-s,0,c]]);m[:3,3]=pivot-m[:3,:3]@pivot;m[1,3]+=.08*wave*16
  poses.extend(round(m[r,col]*(16384 if col<3 else 16))for col in range(4)for r in range(3))
pose=(len(raw)+15)&~15;raw+=bytes(pose-len(raw));raw+=pack('>'+str(len(poses))+'h',*poses);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True);(out/'mesh.bin').write_bytes(raw);report.update(display=display,poseOffset=pose,bones=count,frames=30,heightWorld=70,sourceForm='4/159',sourceGame='Mario Party PAL',originalTriangles=202);(out/'mesh.json').write_text(json.dumps(report,indent=2));print(report)
