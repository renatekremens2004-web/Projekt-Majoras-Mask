"""Retarget the supplied original Kogoro model to the native En_Ah actor."""
from pathlib import Path
import sys,json,re,argparse,hashlib
from struct import unpack_from,pack_into,pack
from math import pi,floor,asin,atan2
import numpy as np
from PIL import Image
from native_bind import matrices
from upl import mesh as source_mesh,skin_palettes,texture
from extract import EXPECTED
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'brundle-labor'))
from build_native import Builder,append,romio,cumulative_patch
from build_quest import write_core_and_bank
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'doctor'))
import mesh as native_mesh

parser=argparse.ArgumentParser(description=__doc__)
for name in ('base','assets','clean','prior','output'):
 parser.add_argument(name,type=Path)
args=parser.parse_args()
ROOT=args.assets
BASE=args.base
for filename,(size,digest) in EXPECTED.items():
 content=(ROOT/filename).read_bytes()
 assert len(content)==size and hashlib.sha256(content).hexdigest()==digest,filename
SOURCE=ROOT/'npc102_std.upl'
bones={}
raw=SOURCE.read_bytes()
for m in re.finditer(rb'102 [A-Za-z0-9 ]+\0',raw):
 name=m.group()[:-1].decode()[4:]
 values=np.array(unpack_from('<9f',raw,m.end())).reshape(3,3)
 bones[name]=values[:2]
mapping={2:'Pelvis',3:'L UpperArm',4:'L Forearm',5:'R UpperArm',6:'R Forearm',7:'Head',
         8:'Pelvis',9:'L Thigh',10:'L Calf',11:'L Foot',12:'R Thigh',13:'R Calf',14:'R Foot'}
# Source-to-target directions for each articulated segment.
source_faces=source_mesh(raw,0x5e,0x1a5a,0x31e46,7)
source_faces+=source_mesh(raw,0x389c3,0x3cb07,0x414d7,111,skin_palettes(raw))
assert len(source_faces)==3697
source_points=[vertex[0] for face in source_faces for vertex in face]
source_floor=min(v[1] for v in source_points)
source_height=max(v[1] for v in source_points)-source_floor
scale=6800/source_height
target_lengths={joint:float(np.linalg.norm(bones[name][1]-bones[name][0]))*scale for joint,name in mapping.items()}
target_lengths[2]=float(np.linalg.norm(bones['Neck'][0]-bones['Pelvis'][0]))*scale
frames=source_faces
groups={}
from scipy.ndimage import distance_transform_edt
atlas=ROOT/'model/kogoro-padded.png'
atlas.parent.mkdir(parents=True,exist_ok=True)
pixels=np.array(texture(ROOT/'102_t01.tm2'))
blank=(pixels[:,:,1]>pixels[:,:,0]*1.2)&(pixels[:,:,1]>pixels[:,:,2]*1.2)
nearest=distance_transform_edt(blank,return_distances=False,return_indices=True)
pixels[blank]=pixels[nearest[0][blank],nearest[1][blank]]
Image.fromarray(pixels).save(atlas)
face_atlas=ROOT/'model/kogoro-face.png'
Image.open(atlas).crop((300,0,512,256)).save(face_atlas)
for face in frames:
 points=np.array([v[0] for v in face])
 if np.linalg.norm(np.cross(points[1]-points[0],points[2]-points[0]))<1e-4:continue
 corners=[]
 for xyz,normal,uv,source_weights in face:
  v=np.array(xyz)
  joint=max(range(20),key=lambda i:source_weights[i])+2
  weights=[int(i==joint-2) for i in range(20)]
  uv=tuple(uv)
  corners.append((*uv,*(v*scale),*normal,*weights))
 # Preserve continuous UVs across the PS2 texture-repeat boundary.
 # Wrapping each corner independently stretches triangles across the atlas.
 ranges=[]
 for axis in (0,1):
  lo=min(v[axis] for v in corners);hi=max(v[axis] for v in corners)
  first=floor(lo+1e-7);last=max(first,floor(hi-1e-7))
  assert last-first<=2,(lo,hi)
  ranges.append(range(first,last+1))
 for u_tile in ranges[0]:
  for v_tile in ranges[1]:
   periodic=[(v[0]-u_tile,v[1]-v_tile,*v[2:]) for v in corners]
   head_face=all(v[8+5] for v in periodic)
   if head_face and all(v[0]>=300/512 for v in periodic):
    periodic=[((v[0]*512-300)/212,*v[1:]) for v in periodic]
    group=('Head',str(face_atlas))
   else:
    group=('Head' if head_face else 'Body',str(atlas))
   groups.setdefault(group,[]).append(periodic)

native_bind=matrices(Builder(BASE.read_bytes()).r.read(1047))
def vertex_transform(matrix_index,position,normal):
 joint=matrix_index+2
 head,tail=bones[mapping[joint]]
 if joint==2:tail=bones['Neck'][0]
 if joint==7:head,tail=bones['Neck']
 if joint==8:tail=head+np.array([0.,-1.,0.])
 axis=tail-head;axis=axis/np.linalg.norm(axis)
 forward=np.array([0.,0.,-1. if joint in (3,4,5,6,8,9,10,12,13) else 1.]);forward-=axis*np.dot(axis,forward);forward/=np.linalg.norm(forward)
 basis=np.stack([axis,forward,np.cross(axis,forward)],axis=1)
 if joint in (11,14):
  basis=native_bind[joint][:3,:3]
  return basis.T@(np.array(position)-head*scale),basis.T@np.array(normal)
 return basis.T@(np.array(position)-head*scale),basis.T@np.array(normal)

mesh,root,report=native_mesh.convert(groups,True,True,vertex_transform,texture_sizes={'Body':(128,64)})
base=BASE.read_bytes();builder=Builder(base)
slot=1047
obj=bytearray(builder.r.read(slot))
# Set the hierarchy to Kogoro's source joint locations and segment lengths.
pelvis=bones['Pelvis'][0]
for limb,source_name in ((3,'L UpperArm'),(5,'R UpperArm')):
 delta=(bones[source_name][0]-pelvis)*scale
 pack_into('>3h',obj,0x9d70+(limb-1)*12,round(delta[1]),round(delta[2]),round(delta[0]))
pack_into('>3h',obj,0x9d70+6*12,round(target_lengths[2]),0,0)
for limb,name in ((9,'L Thigh'),(12,'R Thigh')):
 delta=(bones[name][0]-pelvis)*scale
 pack_into('>3h',obj,0x9d70+(limb-1)*12,0,round(delta[2]),round(delta[0]))
for limb,parent in ((4,3),(6,5),(10,9),(13,12),(11,10),(14,13)):
 pack_into('>3h',obj,0x9d70+(limb-1)*12,round(target_lengths[parent]),0,0)

def replace_channel(animation,joint,axis,values):
 frame_count,frame_data,joint_data,static_count=unpack_from('>H2xIIH',obj,animation)
 assert len(values)==frame_count
 at=append(obj,pack('>'+str(frame_count)+'h',*values),2)
 index=(at-(frame_data&0xffffff))//2
 assert static_count<=index<=65535 and at%2==(frame_data&1)
 pack_into('>H',obj,(joint_data&0xffffff)+joint*6+axis*2,index)

for animation in (0x968,0xddc,0x1860,0x2280):
 n,fd,jd,static=unpack_from('>H2xIIH',obj,animation)
 if animation!=0xddc:
  index=unpack_from('>H',obj,(jd&0xffffff)+2)[0]
  values=[unpack_from('>h',obj,(fd&0xffffff)+2*(index+f if index>=static else index))[0]for f in range(n)]
  rise=round((pelvis[1]-source_floor)*scale)-2731
  replace_channel(animation,0,1,[v+rise for v in values])
# The chair keeps its native seat height. Bend Kogoro's longer thighs gently
# down so his original-length calves and feet can meet the floor.
sit=0xddc
n=unpack_from('>H',obj,sit)[0]
calf=target_lengths[10]
foot_height=(bones['L Foot'][0][1]-source_floor)*scale
drop=2321-calf-foot_height
angle=asin(max(-1,min(1,drop/target_lengths[9])))
thigh_angle=-(pi/2-angle)
for joint,rotation in ((8,(0,0,-16384)),(9,(0,0,round(thigh_angle*32768/pi))),
                       (12,(0,0,round(thigh_angle*32768/pi))),
                       (10,(0,0,round(-thigh_angle*32768/pi))),
                       (13,(0,0,round(-thigh_angle*32768/pi)))):
 for axis,value in enumerate(rotation):replace_channel(sit,joint,axis,[value]*n)
# Stream the larger mesh with the NPC overlay. The fixed object pool retains
# the original small skeleton bank.
dummy=append(mesh,pack('>2I',0xdf000000,0),8)
for i in range(1,16):
 pack_into('>I',obj,0x9d70+i*12+8,0x0b000000|(root if i==15 else dummy))
parent_rotation=np.array([[0.,0.,1.],[0.,1.,0.],[-1.,0.,0.]])@np.array([[0.,1.,0.],[-1.,0.,0.],[0.,0.,1.]])
for joint in (11,14):
 rotation=parent_rotation.T@native_bind[joint][:3,:3]
 angles=(atan2(rotation[2,1],rotation[2,2]),asin(max(-1,min(1,-rotation[2,0]))),atan2(rotation[1,0],rotation[0,0]))
 for axis,angle in enumerate(angles):
  value=(round(angle*32768/pi)+32768)%65536-32768
  replace_channel(sit,joint,axis,[value]*n)
old_object=builder.r.entries[slot][:2]
new_object=builder.place(slot,obj)
object_table=0x11d420+7*8
assert unpack_from('>2I',builder.code,object_table)==old_object
pack_into('>2I',builder.code,object_table,*new_object)

entry=0x109b20+0x253*32
start,end,vram,_,_,profile=unpack_from('>6I',builder.code,entry)
overlay_slot=next(i for i,e in enumerate(builder.r.entries) if e[:2]==(start,end))
overlay=bytearray(builder.r.read(overlay_slot))
draw=unpack_from('>I',overlay,profile-vram+28)[0]-vram
footer_size=unpack_from('>I',overlay,len(overlay)-4)[0]
footer=bytearray(overlay[-footer_size:])
text,data_size,rodata,bss,count=unpack_from('>5I',footer)
assert bss==0
del overlay[-footer_size:]
original=unpack_from('>2I',overlay,draw)
assert original[0]>>26==9 and original[1]>>26==43,original
trampoline=append(overlay,bytes(16),16)
hook=append(overlay,bytes(192),16)
anchor=append(overlay,mesh,16)
def branch(at,to):
 pack_into('>I',overlay,at,0x10000000|(((to-at-4)//4)&65535))
pack_into('>2I',overlay,trampoline,*original)
branch(trampoline+8,draw+8)
pack_into('>I',overlay,trampoline+12,0)
delta=anchor-(hook+24)
instructions=[
 0x27bdffe0,0xafbf001c,0xafa40010,0xafa50014,
 0x04110001,0,  # BAL places the hook's address in ra.
 0x3c080000|((delta>>16)&65535),0x35080000|(delta&65535),
 0x011f4021,0x3c091fff,0x3529ffff,0x01094024,
 0x8caa0000,0x8d4b02b0,0x3c0cdb06,0x358c002c,
 0xad6c0000,0xad680004,0x256b0008,0xad4b02b0,
 0x8fa40010,0x8fa50014,
 0x04110000|(((trampoline-(hook+22*4)-4)//4)&65535),0,
 # Restore the scene's RSP segment after the NPC's original draw returns.
 0x8fa50014,0x8caa0000,0x8d4b02b0,0x3c0cdb06,0x358c002c,
 0xad6c0000,0x3c08801f,0x8d08fa2c,0xad680004,0x256b0008,0xad4b02b0,
 0x8fbf001c,0x27bd0020,0x03e00008,0,
]
pack_into('>'+str(len(instructions))+'I',overlay,hook,*instructions)
branch(draw,hook);pack_into('>I',overlay,draw+4,0)
visited=set()
def fix(at):
 if at in visited:return
 while at not in visited:
  visited.add(at)
  a,b=unpack_from('>2I',mesh,at)
  if a>>24==0xde:fix(b&0xffffff)
  if a==0xd9ffffff and b==0x20000:
   pack_into('>I',overlay,anchor+at+4,0)
  if a>>24==1:
   for vertex in range(b&0xffffff,(b&0xffffff)+((a>>12)&255)*16,16):
    pack_into('>4B',overlay,anchor+vertex+12,225,225,225,255)
  if a>>24==0xda and b>>24==0x0c:
   pack_into('>2I',overlay,anchor+at,0xda380002,0x0d000000|(b&0xffffff))
  if a>>24==0xdf:break
  at+=8
fix(root)
overlay.extend(bytes(-len(overlay)%16))
pack_into('>I',footer,8,len(overlay)-text-data_size)
overlay.extend(footer)
new=builder.place(overlay_slot,overlay)
pack_into('>4I',builder.code,entry,*new,vram,vram+len(overlay))
bank=builder.r.read(41);index=builder.r.read(46);out=bytearray();new_index=bytearray(index)
changes={
 0x28a6:{b'Meine Mutter':b'Kogoro Mori'},
 0x28f3:{b'deine Mutter':b'Kogoro Mori'},
 0x28f6:{b'Mutter':b'Kogoro Mori'},
}
for at in range(0,len(index)-8,8):
 tid,_,a,z=unpack_from('>HHI4xI',index,at)
 msg=bytes(bank[a&0xffffff:z&0xffffff])
 if tid in changes:
  for before,after in changes[tid].items():
   assert before in msg,(tid,before)
   msg=msg.replace(before,after)
  msg=msg.ljust((len(msg)+3)&~3,b'\0')
 pack_into('>I',new_index,at+4,0x07000000|len(out));out.extend(msg)
pack_into('>I',new_index,len(index)-4,0x07000000|len(out))
builder.place(46,new_index,grow=False,compress=False)
write_core_and_bank(builder,out)
romio.repair_checksum(builder.r.data)
dest=args.output;dest.mkdir(parents=True,exist_ok=True)
result=bytes(builder.r.data)
(dest/'test.z64').write_bytes(result)
clean=romio.canonical_rom(args.clean.read_bytes())
prior=args.prior.read_bytes()
assert romio.apply_bps(clean,prior)==base
(dest/'Kogoro-Mori-PAL11.bps').write_bytes(cumulative_patch(clean,prior,base,result))
report.update(sourceTriangles=len(source_faces),sourceHeight=float(source_height),worldStandingHeight=68,
 originalObjectBytes=len(builder.r.read(slot)),meshLocation='En_Ah overlay',
 messageIdsChanged=[hex(i) for i in changes])
(dest/'build-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
