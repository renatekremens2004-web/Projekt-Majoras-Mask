from pathlib import Path
from struct import pack,pack_into,unpack_from as u
from collections import defaultdict
import sys,json,hashlib,subprocess
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor'),str(T/'doctor')]
from build_native import Builder,append,add_dma,get_command,headers,write_scene,romio
from reader import place
from build import object_text
import mesh
source,rig,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(source.read_bytes());models=[]
for model in json.loads((rig/'rigged.json').read_text()):
 assert len(model['poses'])==64,'Regenerate the rig with both walking and carrying animations'
 groups=defaultdict(list)
 for part in model['parts']:groups[('Eye',str(rig/part['texture']))]+=part['triangles']
 data,display,report=mesh.convert(groups,True,shared_joints=False,bone_count=8)
 poses=bytearray()
 for frame in model['poses']:
  for matrix in frame:
   for col in range(4):
    for row in range(3):poses+=pack('>h',round(matrix[row][col]*(16384 if col<3 else 16)))
 pose=append(data,poses,16);models.append((data,display,pose,report))
obj=out/'actor.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'pikmin/actor.c')],check=True)
code,symbol=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,bytes(32),16);info=append(data,bytes(36),16)
for j,(raw,dl,pose,report)in enumerate(models):at=append(data,raw,16);pack_into('>3I',data,info+j*12,at-info,dl,pose)
base=0x80d40000;actor=0x45;entry=0x109b20+actor*32;assert b.code[entry:entry+32]==bytes(32)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;delta=info-origin-16;assert -32768<=delta<32768;target=160+symbol[name];pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
pack_into('>HBBIHHI4I',data,profile,actor,6,0,0x30,1,0,0x570,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+pack('>I',len(ft)+4));slot=8;assert b.r.entries[slot][2]==0xffffffff;vr=place(b,slot,data);pack_into('>8I',b.code,entry,*vr,base,base+len(data),0,base+profile,0,0)
s=bytearray(b.r.read(1229));_,_,rp=get_command(s,0,4);placements=[]
for room,x,y,z in [(0,0,-1605,-1740),(1,30,-1185,-390),(3,-1200,-1185,-780),(9,-1095,0,-255)]:
 old=u('>2I',s,(rp&0xffffff)+room*8);rs=next(i for i,e in enumerate(b.r.entries)if e[:2]==old);r=bytearray(b.r.read(rs));extra=bytearray()
 for j,(dx,dz)in enumerate([(-4,-3),(4,-3),(0,4)]):extra+=pack('>H6hH',actor,x+dx,y,z+dz,0,0,0,j);placements.append({'room':room,'roomSlot':rs,'position':[x+dx,y,z+dz],'color':j})
 lists={}
 for at,op,n,ptr in list(headers(r,3)):
  if op!=1:continue
  p=ptr&0xffffff
  if p not in lists:lists[p]=append(r,r[p:p+n*16]+extra,4)
  r[at+1]=n+3;pack_into('>I',r,at+4,0x03000000|lists[p])
 new=place(b,rs,r);pack_into('>2I',s,(rp&0xffffff)+room*8,*new)
# Correct the earlier Layton greeting flag without changing the old quest bit.
layton=bytearray(b.r.read(1584));shift=u('>I',layton,0x3e8)[0];ori=u('>I',layton,0x580)[0]
assert (shift,ori)in((0x00010e80,0x34420020),(0x00010ec0,0x34420010)),(hex(shift),hex(ori))
pack_into('>I',layton,0x3e8,0x00010ec0);pack_into('>I',layton,0x580,0x34420010);lv=place(b,1584,layton);pack_into('>2I',b.code,0x109b20+0x37*32,*lv)
write_scene(b,0x1b,place(b,1229,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data)
report={'sourceSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'actor':actor,'actorSlot':slot,'sharedOverlayBytes':len(data),'perInstanceBytes':0x570,'heightIncludingLeaf':8,'bonesPerPikmin':8,'walkFrames':32,'carryingFrames':32,'maxCargoPerRoom':1,'laytonGreetingFlag':'99_10 (separate from Joko 99_20)','models':[m[3]for m in models],'placements':placements};(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
