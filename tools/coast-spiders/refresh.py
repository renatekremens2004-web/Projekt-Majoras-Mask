from pathlib import Path
import sys,struct,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'layton'));from reader import *
from build_native import Builder,append
from build import object_text
import argparse
ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('assets',type=Path,help='actors/coast.o, actors/swamp.o and models/{granny,anaconda,swamp}/mesh.*');ap.add_argument('output',type=Path);args=ap.parse_args();root=args.assets;b=Builder(args.base.read_bytes());report=[]
def refresh(actor,obj,meshes,stride,instance):
 ent=0x109b20+actor*32;oldvr,oldend,base,end,_,prof,_,_=struct.unpack_from('>8I',b.code,ent);slot=next(j for j,e in enumerate(b.r.entries)if e[:2]==(oldvr,oldend));old=bytes(b.r.read(slot));ftsize=struct.unpack_from('>I',old,len(old)-4)[0];foot=len(old)-ftsize;ts,ds,rs,bs,nr=struct.unpack_from('>5I',old,foot);assert nr==4
 info=16+struct.unpack_from('>h',old,18)[0];oldprofile=prof-base
 code,sym=object_text(obj);nts=(160+len(code)+15)&~15;data=bytearray(nts);data[160:160+len(code)]=code
 count=3 if actor==0x40 else 2;oldinfo=info;profile=append(data,old[oldprofile:oldprofile+32],16);info=append(data,old[oldinfo:oldinfo+count*stride],16)
 blocks=[foot]
 for role in range(count):
  at=oldinfo+role*stride;blocks.append(at+struct.unpack_from('>I',old,at)[0])
  if stride==88:
   blocks.extend(at+v for v in struct.unpack_from('>3I',old,at+68)if v)
 blocks=sorted(set(blocks))
 for role in range(count):
  at=info+role*stride;oat=oldinfo+role*stride
  if role in meshes:
   directory=meshes[role];m=json.loads((directory/'mesh.json').read_text());raw=(directory/'mesh.bin').read_bytes();fields=[m[k]for k in ('display','rig','frames','bones','pool')]
  else:
   anchor=oat+struct.unpack_from('>I',old,oat)[0];stop=next(v for v in blocks if v>anchor);raw=old[anchor:stop];fields=list(struct.unpack_from('>5I',old,oat+4))
  anchor=append(data,raw,16);struct.pack_into('>6I',data,at,anchor-at,*fields)
  if actor==0x40 and role==0:struct.pack_into('>3h',data,at+24+32,36,80,0)
  if stride==88:
   for j,delta in enumerate(struct.unpack_from('>3I',old,oat+68)):
    if delta:
     start=oat+delta;stop=next(v for v in blocks if v>start);script=append(data,old[start:stop]);struct.pack_into('>I',data,at+68+j*4,script-at)
 for j,name in enumerate(('init','destroy','update','draw')):
  origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;assert -32768<=imm<=32767
  struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
 if actor==0x40:data[profile+2]=5
 struct.pack_into('>I4I',data,profile+12,instance,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',nts,len(data)-nts,0,bs,4,*[0x82000000|(profile-nts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4))
 vr=place(b,slot,data);struct.pack_into('>8I',b.code,ent,*vr,base,base+len(data)+bs,0,base+profile,0,0);report.append({'actor':hex(actor),'slot':slot,'bytes':len(data),'instance':instance,'modelsRebaked':list(meshes)})
refresh(0x40,root/'actors/coast.o',{0:root/'models/granny',1:root/'models/anaconda'},68,0x1e0+47*128+256)
refresh(0x37,root/'actors/swamp.o',{1:root/'models/swamp'},88,0x1e0+55*128)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_bytes(b.r.data);args.output.with_suffix('.json').write_text(json.dumps(report,indent=2));print(report)
