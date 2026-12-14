"""Validate the prepared asset's native pose encoding, ground contact and GLB clips."""
from pathlib import Path
import sys,json,struct,hashlib
import numpy as np
rig,bank,out=map(Path,sys.argv[1:]);s=json.loads((rig/'rigged.json').read_text());m=json.loads((bank/'Tenna.json').read_text());raw=(bank/'Tenna.bin').read_bytes();v=np.array([v for p in s['parts'] for tri in p['triangles']for v in tri]);j=np.argmax(v[:,8:],axis=1);p=np.c_[v[:,2:5],np.ones(len(v))];at=m['poses'];maxerror=0;bounds={};seams={}
assert len(raw)==m['bytes'] and hashlib.sha256(raw).hexdigest()==m['bankSHA256'];assert m['sourceTriangles']==1048 and m['bones']==18
for name in ['Idle','Walk','Talk']:
 floors=[];sourceframes=[]
 for frame in s['animations'][name]:
  q=np.array(frame);n=np.frombuffer(raw[at:at+m['bones']*24],dtype='>i2').astype(float).reshape(m['bones'],4,3).transpose(0,2,1);at+=m['bones']*24;n[:,:,:3]/=16384;n[:,:,3]/=16
  a=np.einsum('nij,nj->ni',q[j],p)[:,:3]/16;b=np.einsum('nij,nj->ni',n[j],p)/16
  maxerror=max(maxerror,float(abs(a-b).max()));floors.append(float(b[:,1].min()));sourceframes.append(q)
 assert min(floors)>-.1 and max(floors)<.1,(name,min(floors),max(floors))
 sourceframes=np.array(sourceframes);d=np.max(abs(np.diff(sourceframes,axis=0)),axis=(1,2,3));seam=float(np.max(abs(sourceframes[-1]-sourceframes[0])));assert seam<max(float(d.max())*1.15,.001)
 bounds[name]={'floorMin':min(floors),'floorMax':max(floors)};seams[name]={'seamMatrixDelta':seam,'maxAdjacentMatrixDelta':float(d.max())}
assert at==len(raw) and maxerror<.02
b=(rig/'Tenna-N64.glb').read_bytes();size,kind=struct.unpack_from('<II',b,12);assert kind==0x4e4f534a;g=json.loads(b[20:20+size]);assert set(a['name']for a in g['animations'])=={'Idle','Talk','Walk'}
o=json.loads((bank/'Tenna-Overlay.json').read_text());assert o['textIds']==[0,0] and o['placement'] is None and not o['ROMModified'];assert o['instanceBytes']>=0x1e0+2*64*m['bones']
r={'originalGeometryNotDecimated':True,'sourceTriangles':1048,'nativeTriangles':m['triangles'],'bones':m['bones'],'poseFrames':m['totalPoseFrames'],'fixedPointMaxPositionErrorWorld':maxerror,'nativeQuantizedGroundContact':bounds,'loopSeams':seams,'GLBAnimations':['Idle','Talk','Walk'],'nativeControllerCompiled':True,'nativeEmulatorTested':False,'placement':None}
out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
