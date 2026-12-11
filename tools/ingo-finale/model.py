"""Convert the supplied DS flamingo, keeping its 18 original rigid bones."""
from pathlib import Path
from collections import defaultdict
from struct import pack
import sys,math,json
import numpy as np
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'layton'),str(T/'doctor')]
from source import read_model
from mesh import convert

def build(source,out):
    out.mkdir(parents=True,exist_ok=True)
    names,parents,local,world,inv,faces=read_model(source/'flamingo (rigged).dae')
    assert len(names)==18 and len(faces)==118
    # The DAE's inverse-bind matrices retain a Z-up export transform. Its mesh
    # and joint nodes are already Y-up. Derive a consistent bind from the nodes.
    pivots=world[:,:3,3];scale=80/10.22998*16
    groups=defaultdict(list)
    for mat,corners in faces:
        groups[('Flamingo',str(source/'lambert2.png'))].append([
            (*uv,* (pos*scale),*normal,*weights)for pos,normal,uv,weights in corners])
    mesh,display,stats=convert(groups,True,shared_joints=False,bone_count=18)
    poses=bytearray();pose_arrays=[]
    def rot(axis,a):
        c,s=math.cos(a),math.sin(a);m=np.eye(4)
        if axis==0:m[:3,:3]=[[1,0,0],[0,c,-s],[0,s,c]]
        else:m[:3,:3]=[[c,-s,0],[s,c,0],[0,0,1]]
        return m
    for mode in range(5):
        for frame in range(32):
            wave=math.sin(frame*math.tau/32);u=frame/31;mats=[]
            for j in range(18):
                a=0.;axis=0
                if j==1:a=.014*wave
                if j in(2,12):axis=2;a=(1 if j==2 else -1)*(.78+(0 if mode==0 else .13*wave))
                if j in(3,13):axis=2;a=(-1 if j==3 else 1)*.52
                if j in(4,14):a=(1 if j==4 else -1)*(.32 if mode==0 else .025)*wave
                if j in(5,15):a=max(0,(1 if j==5 else -1)*wave)*(.46 if mode==0 else .03)
                if j in(6,16):a=-(1 if j==6 else -1)*(.18 if mode==0 else .015)*wave
                if j in(8,10,11):a=(.035 if mode==1 else .018)*wave
                if mode==2 and j in(7,8,9,10):a=-.055+.018*wave
                if mode>=2:
                    charge=u*u*(3-2*u)
                    kick=math.exp(-u*9)*math.sin(u*math.pi*2)
                    amount=charge if mode==2 else 1 if mode==3 else 1-charge
                    if j==1:a=-.10*amount + (.16*kick if mode==3 else 0)
                    if j in(2,12):axis=2;a=(1 if j==2 else -1)*(.78-1.10*amount)
                    if j in(3,13):axis=2;a=(-1 if j==3 else 1)*(.52-.30*amount)
                    if j in(4,14):a=.15*amount
                    if j in(5,15):a=-.23*amount
                    if j in(6,16):a=.08*amount
                    if j in(7,8,9,10):a=(.09*amount if mode==2 else -.10*amount)+(.10*kick if mode==3 else 0)
                    if j==11:a=-.10*amount+(.25*kick if mode==3 else 0)
                    if j==17:a=.16*amount
                p=pivots[j]*scale;trans=np.eye(4);trans[:3,3]=p
                m=(mats[parents[j]]if parents[j]>=0 else np.eye(4))@trans@rot(axis,a)@np.linalg.inv(trans)
                mats.append(m)
                for col in range(4):
                    for row in range(3):
                        v=round(m[row,col]*(16384 if col<3 else 16))
                        assert -32768<=v<32768,(j,row,col,v)
                        poses+=pack('>h',v)
            pose_arrays.append(np.array(mats))
    (out/'mesh.bin').write_bytes(mesh);(out/'poses.bin').write_bytes(poses)
    # A portrait rendered from the supplied model and texture, not a new model.
    from PIL import Image,ImageDraw
    tex=Image.open(source/'lambert2.png').convert('RGB');im=Image.new('RGB',(256,256),(33,29,53));dr=ImageDraw.Draw(im)
    m=pose_arrays[40];triangles=[]
    for mat,pts in faces:
        qs=[];uvs=[]
        for pos,n,uv,w in pts:
            q=m[int(np.argmax(w))]@np.r_[pos*scale,1];q=q[:3]/scale
            qs.append((q[0]*.91+q[2]*.42,q[1],q[2]*.91-q[0]*.42));uvs.append(uv)
        uv=np.mean(uvs,axis=0);color=tex.getpixel((round(min(1,max(0,uv[0]))*63),round((1-min(1,max(0,uv[1])))*63)))
        triangles.append((sum(q[2]for q in qs)/3,qs,color))
    for depth,qs,color in sorted(triangles):dr.polygon([(128+q[0]*27,283-q[1]*27)for q in qs],fill=color)
    im.save(out/'Ingo-Portraet.png');im=im.resize((32,32),Image.Resampling.LANCZOS)
    portrait=pack('>1024H',*[((r>>3)<<11)|((g>>3)<<6)|((b>>3)<<1)|1 for r,g,b in im.getdata()])
    (out/'portrait.rgba16').write_bytes(portrait)
    stats.update(originalTriangles=118,bones=18,walkFrames=32,talkFrames=32,chargeFrames=32,firingFrames=32,recoveryFrames=32,poseBytes=len(poses),heightWorld=80,display=display)
    (out/'model.json').write_text(json.dumps(stats,indent=2));return mesh,display,poses,portrait,stats

if __name__=='__main__':build(*map(Path,sys.argv[1:]))
