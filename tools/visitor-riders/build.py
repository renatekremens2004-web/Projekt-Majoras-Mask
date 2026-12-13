"""Pose the existing Visitors astride the native bandit animals, data only."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,math,json,hashlib
import numpy as np
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,romio
from reader import place
SCALE=.0075
PARENTS=[-1,0,1,0,3,0,5,6,7,8,9,6,11,6,13,14]

def unpack_matrix(data,at):
 words=u('>16h16H',data,at)
 return np.array([words[j]+words[j+16]/65536 for j in range(16)]).reshape((4,4)).T

def pack_matrix(m):
 values=[round(m[r,c]*65536)for c in range(4)for r in range(4)]
 assert all(-(1<<31)<=v<(1<<31)for v in values)
 return pack('>16H16H',*[v>>16&65535 for v in values],*[v&65535 for v in values])

def rotate_x(degrees):
 a=math.radians(degrees);c,s=math.cos(a),math.sin(a)
 return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def align(a,b):
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=float(a@b)
 if c>.99999999:return np.eye(3)
 if c<-.99999999:
  axis=np.cross(a,[1,0,0]if abs(a[0])<.9 else[0,1,0]);axis/=np.linalg.norm(axis);return 2*np.outer(axis,axis)-np.eye(3)
 k=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
 return np.eye(3)+k+k@k/(1+c)

def posed_matrices(raw,pose):
 scale=np.diag([SCALE,SCALE,SCALE,1]);original=[scale@unpack_matrix(raw,pose+j*64)for j in range(16)];old=[m[:3,3]for m in original];frames=[]
 # The native saddle anchor is about fifteen units behind the actor origin.
 # Existing yaw inversion maps this positive source-Z offset onto that anchor.
 shift=np.array([0.,0.,15.5]);root=old[0]
 for frame in range(20):
  phase=math.tau*frame/20;lean=rotate_x(-6+1.3*math.sin(phase*2));new=[]
  for j,m in enumerate(original):
   q=m.copy()
   if j>=5:q[:3,:3]=lean@m[:3,:3];q[:3,3]=root+lean@(old[j]-root)+shift
   else:q[:3,3]=old[j]+shift
   new.append(q)
  def bone(j,origin,direction,old_vector):
   direction=np.asarray(direction,float);direction/=np.linalg.norm(direction);r=align(old_vector,direction);q=original[j].copy();q[:3,:3]=r@q[:3,:3];q[:3,3]=origin;new[j]=q
   return origin+direction*np.linalg.norm(old_vector)
  # Hips remain on the saddle; thighs spread over the barrel, knees flex,
  # and both lower legs hang outside the animal instead of through its back.
  for thigh,shin,side in[(1,2,1),(3,4,-1)]:
   hip=new[thigh][:3,3];knee=bone(thigh,hip,[side*.92,-.25,-.30],old[shin]-old[thigh]);end=np.array([3.54,-46.76,-2.77])if shin==2 else np.array([-.765,-49.88,.28]);bone(shin,knee,[side*.015,-.96,.28],end-old[shin])
  # Elbows bend forward; wrists meet the near end of the native reins.
  for upper,fore,hand,tip,side in[(7,8,9,10,-1),(13,14,15,None,1)]:
   shoulder=new[upper][:3,3];elbow=bone(upper,shoulder,[side*.58,-.36,-.73],old[fore]-old[upper]);wrist=bone(fore,elbow,[-side*.40,-.12,-.908],old[hand]-old[fore]);hand_r=align(old[hand]-old[fore],np.array([-side*.40,-.12,-.908]));new[hand][:3,:3]=hand_r@original[hand][:3,:3];new[hand][:3,3]=wrist
   if tip is not None:new[tip][:3,:3]=hand_r@original[tip][:3,:3];new[tip][:3,3]=wrist+hand_r@(old[tip]-old[hand])
  # A small head nod, layered over the fixed seated pose, follows the ride.
  head=new[12][:3,3].copy();nod=rotate_x(1.5*math.sin(phase*2+.7));new[12][:3,:3]=nod@new[12][:3,:3];new[12][:3,3]=head
  frames.append([np.linalg.inv(scale)@m for m in new])
 return frames

def build(source,out):
 out.mkdir(exist_ok=True,parents=True);b=Builder(source.read_bytes());before=hashlib.sha256(b.source).hexdigest();raw=bytearray(b.r.read(127));info=19472;words=u('>11I',raw,info);assert words[0]==info;visitor,display,pose=words[8:11];source_vis=b.r.read(489);assert display==0x0f00eec0 and pose==0xf6c0;length=20*16*64;start=visitor+pose;assert raw[start:start+length]==source_vis[pose:pose+length]
 frames=posed_matrices(source_vis,pose);replacement=b''.join(pack_matrix(m)for f in frames for m in f);assert len(replacement)==length
 raw[start:start+length]=replacement;place(b,127,raw,grow=False);romio.repair_checksum(b.r.data);assert bytes(b.r.read(127))==raw
 # All executable bytes, mesh/texture data, horse objects and other actors stay.
 original=bytearray(Builder(source.read_bytes()).r.read(127));original[start:start+length]=replacement;assert original==raw
 (out/'final.z64').write_bytes(b.r.data);(out/'seated-poses.bin').write_bytes(replacement);report={'sourceSHA256':before,'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'slot':127,'poseOffsetInOverlay':start,'poseBytes':length,'frameCount':20,'bones':16,'nativeMeshTexturesAndRuntimePreserved':True,'nativeHorseAndQuestDataPreserved':True,'saddleOffsetSourceZ':15.5,'legPose':'spread thighs and bent knees, shins outside the barrel','armPose':'elbows bent toward reins'};(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));return frames
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
