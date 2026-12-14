"""Append the supplied Source character to the cumulative Jabu room; preserve existing content."""
from pathlib import Path
import sys,struct,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,append,model,get_command,segment_ptr,extend_collision,Collision,write_scene,romio
from reader import place
from build import object_text
from native_material import model
src,obj,out=map(Path,sys.argv[1:]);b=Builder(src.read_bytes());room=bytearray(b.r.read(1561));scene=bytearray(b.r.read(1560));frames=json.loads(Path(__file__).with_name('frames.json').read_text());assert len(frames)==12
mapping={}
for i,(_,tri)in enumerate(frames[0]['faces']):
 for j,v in enumerate(tri):
  poses=[frames[f]['faces'][i][1][j]for f in range(12)];key=tuple(v)
  if key in mapping:assert poses==mapping[key],'Shared rest vertex has different deformations'
  mapping[key]=poses
blocks=[bytearray()for _ in range(12)]
reference=bytearray()
def vertex_pack(vertices):
 off=len(reference)
 for vertex in vertices:
  poses=mapping[tuple(vertex)]
  for f,v in enumerate(poses):blocks[f].extend(struct.pack('>3h3Bx',*v[:3],*v[8:11]))
  reference.extend(struct.pack('>3hH2h4B',*poses[0][:3],0,*[q*2 for q in poses[0][3:5]],*poses[0][8:11],255))
 return segment_ptr(14,off)
start=len(room);root=model(room,frames[0],{},vertex_pack=vertex_pack)
# Body/eye texture alpha is a Source Phong mask, not transparency.
# Retain opaque texels and use original deformed normals with native room lights.
for at in range((start+7)&~7,len(room)-7,8):
 if struct.unpack_from('>2I',room,at)==(0xd9fdffff,0):struct.pack_into('>2I',room,at,0xd9ffffff,0x00020000)
poses=[segment_ptr(3,append(room,b''.join(blocks[:4]),16)),segment_ptr(3,append(room,b''.join(blocks[4:]),16))];buffers=[segment_ptr(3,append(room,reference,16))for _ in range(3)]
wrapper=segment_ptr(3,append(room,struct.pack('>8I',0xdb060038,0,0xde000000,segment_ptr(3,root),0xdb060038,0,0xdf000000,0),8))
actcommand,count,ap=get_command(room,0,1);entries=room[ap:ap+count*16];assert all(struct.unpack_from('>H',entries,j*16+14)[0]!=14 for j in range(count)),'Character already installed; rebuild from the documented baseline';actor=(104,-360,-735)
newactors=append(room,entries+struct.pack('>H6hH',0x31,*actor,7,(0<<7)|127,127,14));struct.pack_into('>BB2xI',room,actcommand,1,count+1,segment_ptr(3,newactors))
vr=place(b,1561,room,compress=False);_,nr,rp=get_command(scene,0,4);assert nr==1;struct.pack_into('>2I',scene,rp,*vr)
# The character uses a native moving OC cylinder; no static obstacle is added.
write_scene(b,1,place(b,1560,scene))
ent=0x109b20+0x31*32;vs,ve,base,end,_,prof,_,_=struct.unpack_from('>8I',b.code,ent);old=bytes(b.r.read(1583));oi=16+struct.unpack_from('>h',old,18)[0];meta=bytearray(old[oi:oi+280]);struct.pack_into('>I',meta,192+6*4,wrapper);struct.pack_into('>2I',meta,80,*poses);struct.pack_into('>4I',meta,112,*buffers,len(reference)//16);collider=bytearray(b.r.read(281)[0xe70:0xe9c]);struct.pack_into('>3h',collider,32,10,50,0);meta[140:184]=collider
code,sym=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,old[prof-base:prof-base+32],16);info=append(data,meta,16)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;assert -32768<=imm<32768
 struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,0x200,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));va=place(b,1583,data);struct.pack_into('>8I',b.code,ent,*va,base,base+len(data),0,base+profile,0,0)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);out.write_bytes(b.r.data)
report={'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'triangles':len(frames[0]['faces']),'roomBytes':len(room),'sourceBones':64,'nativeVertexFrames':12,'vertexBufferBytes':len(reference),'RSPMutableBuffers':3,'heightWorld':58,'position':actor,'sourceRigRetainedInBlend':True,'nativeRoomLighting':True,'newDialogue':False}
out.with_suffix('.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
