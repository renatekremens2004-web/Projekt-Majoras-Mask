"""Convert the supplied DynOS Wawaluigi, including its original rest transforms."""
from pathlib import Path
from collections import defaultdict
import io,json,sys,math,re
from struct import pack
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wawario'))
from dynos import Dynos
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'doctor'))
import mesh

def signed(x):return (x+32768)%65536-32768

def graph(x,name):
 words=x.nodes[name];at=0
 def seq(end=False):
  nonlocal at
  nodes=[]
  while at<len(words):
   w=words[at];op=w&255;p=w>>8&255
   if op==5:at+=1;return nodes
   if op in(1,3):at+=1;break
   assert op!=4,(name,at)
   count={0:2,2:2,0xb:1,0xe:2,0x13:3,0x15:2,0x16:2,0x18:2,0x1c:3,0x1d:2,0x20:1}.get(op)
   if op==0x10:count=({0:4,1:2,2:2,3:1}[p>>4&7])
   if op in(0x11,0x12,0x14):count=2
   if op in(0x10,0x11,0x12,0x14,0x1d)and p&128:count+=1
   assert count,(name,at,hex(op))
   row=words[at:at+count];at+=count;children=[]
   if at<len(words)and words[at]==4:at+=1;children=seq(True)
   nodes.append((row,children))
  return nodes
 return seq()

def rotation(v):
 a,b,c=np.radians(v);cx,sx=math.cos(a),math.sin(a);cy,sy=math.cos(b),math.sin(b);cz,sz=math.cos(c),math.sin(c)
 # SM64's mtxf_rotate_zxy_and_translate convention.
 return np.array([[cy*cz+sx*sy*sz,-cy*sz+sx*sy*cz,cx*sy,0],[cx*sz,cx*cz,-sx,0],[-sy*cz+sx*cy*sz,sy*sz+sx*cy*cz,cx*cy,0],[0,0,0,1.]])

def build(source,out):
 out.mkdir(exist_ok=True,parents=True);x=Dynos(source);draws=[]
 anim=(T/'wawario/idle_C5.inc.c').read_text()
 indices=[int(q,16)for q in re.findall('0x([A-Fa-f0-9]+)',anim.split('anim_C5_indices[] = {')[1].split('}')[0])]
 values=[signed(int(q,16))for q in re.findall('0x([A-Fa-f0-9]+)',anim.split('anim_C5_values[] = {')[1].split('}')[0])]
 frame=0;channel=0
 def channel3():
  nonlocal channel
  out=[]
  for j in range(3):
   count,offset=indices[channel:channel+2];channel+=2;out.append(values[offset+min(frame,count-1)])
  return out
 def animation_rotation(v):
  a,b,c=np.array(v)*math.pi/32768;cx,sx=math.cos(a),math.sin(a);cy,sy=math.cos(b),math.sin(b);cz,sz=math.cos(c),math.sin(c)
  return np.array([[cy*cz,sx*sy*cz-cx*sz,cx*sy*cz+sx*sz,0],[cy*sz,sx*sy*sz+cx*cz,cx*sy*sz-sx*cz,0],[-sy,sx*cy,cx*cy,0],[0,0,0,1.]])
 def walk(nodes,matrix):
  nonlocal channel
  for row,children in nodes:
   w=row[0];op=w&255;p=w>>8&255;m=matrix.copy();dl=None
   xyz=lambda:[signed(w>>16),signed(row[1]&65535),signed(row[1]>>16)]
   if op in(0x11,0x14):t=np.eye(4);t[:3,3]=xyz();m=m@t
   if op==0x13:
    trans=np.array(xyz(),dtype=float)
    if channel==0:trans+=channel3()
    t=animation_rotation(channel3());t[:3,3]=trans;m=m@t
   if op==0x12:m=m@rotation(xyz())
   if op==0x10:
    layout=p>>4&7
    if layout==0:
     v=[signed(z)for word in row[1:4]for z in(word&65535,word>>16)];t=rotation(v[3:]);t[:3,3]=v[:3]
    elif layout in(1,2):t=np.eye(4)if layout==1 else rotation(xyz());t[:3,3]=xyz()if layout==1 else[0,0,0]
    else:t=rotation([0,signed(w>>16),0])
    m=m@t
   if op==0x1d:m=m@np.diag([row[1]/65536]*3+[1.])
   if op==0x13:dl=row[2]
   if op==0x15:dl=row[1]
   if op in(0x10,0x11,0x12,0x14,0x1d)and p&128:dl=row[-1]
   if isinstance(dl,tuple)and '_Wing_'not in dl[0]:draws.append((dl[0],m.copy()))
   if op in(0,2):walk(graph(x,row[1][0]),m)
   if op==0xe:children=children[:1]
   walk(children,m)
 poses=[]
 for frame in range(30):
  channel=0;draws=[];walk(graph(x,'wawaluigi_geo'),np.eye(4));assert channel==126,channel;poses.append(draws)
 draws=poses[0];print('display nodes',[(n,m[:3,3].round(1).tolist())for n,m in draws])
 palette={'PANTS':'4207A8','SHIRT':'0066FF','GLOVES':'FFFFFF','SHOES':'3152CB','HAIR':'735200','SKIN':'FEC179','CAP':'0066FF','EMBLEM':'FCB400'}
 textures={};groups=defaultdict(list);record=[]
 def material(name):
  if name in textures:return textures[name]
  tag=next((k for k in palette if '__'+k+'_'in name),'SKIN');rgb=tuple(bytes.fromhex(palette[tag]))
  if 'Mustache'in name:rgb=(25,14,9)
  for w,v in x.nodes[name]:
   if w>>24==0xdc and isinstance(v,tuple) and len(x.nodes[v[0]])==24:rgb=tuple(x.nodes[v[0]][8:11])
  refs=[v[0]for w,v in x.nodes[name]if w>>24==0xfd and isinstance(v,tuple)]
  refs=[n for n in refs if x.nodes[n]]
  if refs:
   im=Image.open(io.BytesIO(x.nodes[refs[0]])).convert('RGBA');a=np.asarray(im).astype(float);alpha=a[:,:,3:4]/255
   if 'f3dlite_material' in name:
    a[:,:,:3]=0
   elif 'Sideburns'in name:
    second=np.asarray(Image.open(io.BytesIO(x.nodes[refs[1]])).convert('RGBA')).astype(float)
    a[:,:,:3]=np.minimum(255,a[:,:,:3]+second[:,:,:3])*np.array(rgb)/255
   elif 'Logo'in name and len(refs)>1:
    second=np.asarray(Image.open(io.BytesIO(x.nodes[refs[1]])).convert('RGBA')).astype(float)[:,:,:3]/255
    a[:,:,:3]=(a[:,:,:3]-np.array(rgb))*second+np.array(rgb)
    a[:,:,:3]=a[:,:,:3]*alpha+np.array(tuple(bytes.fromhex(palette['CAP'])))*(1-alpha);a[:,:,3]=255
   else:
    # The source combiner blends the texture over palette lighting, preserving
    # white teeth/buttons and skin/cloth in transparent texels.
    a[:,:,:3]=a[:,:,:3]*alpha+np.array(rgb)*(1-alpha);a[:,:,3]=255
   im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
  else:im=Image.new('RGBA',(32,32),(*rgb,255))
  path=out/(name+'.png');im.save(path);textures[name]=(str(path),im.size);return textures[name]
 def display(name,m,state,cache,bone):
  for a,b in x.nodes[name]:
   op=a>>24
   if op==0xde:
    n=b[0]
    if n.startswith('mat_wawaluigi'):state[0]=n
    display(n,m,state,cache,bone)
   elif op==1:
    n=(a>>12)&255;v0=((a>>1)&127)-n
    for j,v in enumerate(x.nodes[b[0]][b[1]:b[1]+n]):cache[v0+j]=v
   elif op in(5,6):
    for bits in([a]if op==5 else[a,b]):
     inds=[bits>>k&127 for k in(17,9,1)];mat=state[0];path,(tw,th)=material(mat);pts=[]
     for idx in inds:
      vx,vy,vz,flag,s,t,nx,ny,nz,alpha=cache[idx];v=m@np.array([vx,vy,vz,1]);normal=m[:3,:3]@np.array([signed(q if q<128 else q-256)for q in(nx,ny,nz)]);normal/=max(np.linalg.norm(normal),1e-8)
      pts.append([s/(tw*32),t/(th*32),*v[:3],*normal,*[int(j==bone)for j in range(len(draws))]])
     groups[(mat,path)].append(pts);record.append((mat,pts))
 for bone,(name,m)in enumerate(draws):display(name,m,[None],{},bone)
 allpts=[p for tris in groups.values()for tri in tris for p in tri];bounds=[(min(p[k+2]for p in allpts),max(p[k+2]for p in allpts))for k in range(3)];scale=92/(bounds[1][1]-bounds[1][0]);base=bounds[1][0]
 for tris in groups.values():
  for tri in tris:
   for p in tri:p[2:5]=[p[2]*scale*16,(p[3]-base)*scale*16,p[4]*scale*16]
 # Bake the two cutout curls into geometry. This keeps native opaque state
 # and avoids grey rectangular fringes or alpha-state leaks into other actors.
 for (mat,path),tris in list(groups.items()):
  if 'Sideburns'not in mat and 'f3dlite_material'not in mat:continue
  im=Image.open(path).convert('RGBA');mask=np.asarray(im.resize((16,16),Image.Resampling.BOX))[:,:,3];clean=[]
  for tri in tris:
   for y in range(16):
    for xcell in range(16):
     if mask[y,xcell]<128:continue
     poly=mesh.clip(mesh.clip(mesh.clip(mesh.clip(tri,0,xcell/16,True),0,(xcell+1)/16,False),1,y/16,True),1,(y+1)/16,False)
     for j in range(1,len(poly)-1):clean.append((poly[0],poly[j],poly[j+1]))
  groups[(mat,path)]=clean
  arr=np.asarray(im).copy();arr[:,:,3]=255;Image.fromarray(arr).save(path)
 data,dl,report=mesh.convert(groups,True,shared_joints=False,bone_count=len(draws),texture_sizes={k:((64,32)if 'Mouth'in k else(32,32))for k,p in groups})
 (out/'geometry.json').write_text(json.dumps({'triangles':[(k[0],tri)for k,tris in groups.items()for tri in tris],'textures':{k:p for k,p in groups}},separators=(',',':')))
 transform=np.diag([scale*16]*3+[1.]);transform[1,3]=-base*scale*16
 # Reorient the native Mario forward axis (+Z after its root rotation).
 matrices=[]
 for row in poses:
  for j,(name,m)in enumerate(row):
   q=transform@m@np.linalg.inv(draws[j][1])@np.linalg.inv(transform)
   matrices.extend(round(q[r,c]*(16384 if c<3 else 16))for c in range(4)for r in range(3))
 poseOffset=(len(data)+15)&~15;data.extend(bytes(poseOffset-len(data)));data.extend(pack('>'+str(len(matrices))+'h',*matrices))
 report.update(sourceTriangles=len(record),heightWorld=92,sourceBounds=bounds,bones=len(draws),frames=30,poseOffset=poseOffset);return data,dl,report
if __name__=='__main__':
 data,dl,report=build(Path(sys.argv[1]),Path(sys.argv[2]));print(dl,report);Path(sys.argv[2],'mesh.bin').write_bytes(data);Path(sys.argv[2],'mesh.json').write_text(json.dumps({'display':dl,**report},indent=2))
