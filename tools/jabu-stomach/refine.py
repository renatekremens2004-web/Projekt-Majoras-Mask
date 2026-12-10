from pathlib import Path
import sys,struct,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'jabu-stomach'));from install import build_room,build_scene,collision
sys.path.insert(0,str(T/'layton'));from reader import *
from build_native import Builder,append,add_dma,write_scene
from build import object_text
import argparse
ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('mouth_reference',type=Path);ap.add_argument('oot_scene',type=Path);ap.add_argument('oot_room9',type=Path);ap.add_argument('props',type=Path);ap.add_argument('actor',type=Path);ap.add_argument('music',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();root=args.output;root.mkdir(parents=True,exist_ok=True);b=Builder(args.base.read_bytes());old=Builder(args.mouth_reference.read_bytes());oldroom=b.r.entries[1561][:2];oldscene=bytes(b.r.read(1560))
room,faces,models=build_room(json.loads(args.props.read_text()),bytearray(args.oot_room9.read_bytes()),old.r.read(1561),old.r.read(1560));sourceScene=bytearray(args.oot_scene.read_bytes());faces=collision(sourceScene)+faces
roomvr=place(b,1561,room);scene=build_scene(oldscene,roomvr,faces,sourceScene)
for at in range(0,len(scene),8):
 if scene[at]==0x15:scene[at+7]=86;break
 if scene[at]==0x14:raise AssertionError('missing music')
write_scene(b,1,place(b,1560,scene))
seq=args.music.read_bytes();slot,vr=add_dma(b,seq+bytes(-len(seq)%16));# audio loads direct ROM bytes, so it must be uncompressed
place(b,slot,seq+bytes(-len(seq)%16),grow=False,compress=False);musicRom=b.r.entries[slot][2]
# Retain the current dialogue IDs and original script while rebuilding only the room overlay.
ent=0x109b20+0x31*32;vstart,vend,base,end,_,prof,_,_=struct.unpack_from('>8I',b.code,ent);oldslot=next(j for j,e in enumerate(b.r.entries)if e[:2]==(vstart,vend));raw=bytes(b.r.read(oldslot));info=16+struct.unpack_from('>h',raw,18)[0];oldprofile=prof-base;textscript=raw[info+80:info+90]
code,sym=object_text(args.actor);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,raw[oldprofile:oldprofile+32],16);info=append(data,struct.pack('>20I',*models)+textscript+bytes(2)+struct.pack('>2I',musicRom,len(seq)),16)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,0x164,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));vr=place(b,oldslot,data);struct.pack_into('>8I',b.code,ent,*vr,base,base+len(data),0,base+profile,0,0)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(root/'test.z64').write_bytes(b.r.data)
report={'roomBytes':len(room),'sceneBytes':len(scene),'nativeJabuLoopBytes':len(seq),'nativeLoopSeconds':3072/48*60/76,'musicMaster':62,'nativeMMFonts':[3,32],'originalScoreTempoAndNoteLayers':True,'musicDMASlot':slot,'musicPhysical':musicRom,'roomActorSlot':oldslot,'roomOnlyAliasMappingRestoredOnExit':True,'mouthJointZ':430,'mouthJointFloorY':-200,'mouthJointFloorX':[-60,60],'mouthJointMaxWidth':160,'mouthJointHeight':160,'originalMouthTexturePointersRelocatedToRoom':True,'mouthTint':'wine red; neutral teeth preserved','romSHA256':hashlib.sha256(b.r.data).hexdigest()};(root/'build.json').write_text(json.dumps(report,indent=2));print(report)
