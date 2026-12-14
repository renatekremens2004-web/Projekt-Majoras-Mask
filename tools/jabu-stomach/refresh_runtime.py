"""Refresh only the Jabu runtime; retain all room/model/music metadata.

Usage: refresh_runtime.py BASE.z64 ACTOR.o OUTPUT.z64
"""
import sys,struct,json,hashlib
from pathlib import Path
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')];from build_native import Builder,append,romio
from reader import place
from build import object_text
src=Path(sys.argv[1]);b=Builder(src.read_bytes());ent=0x109b20+0x31*32
vs,ve,base,end,_,prof,_,_=struct.unpack_from('>8I',b.code,ent);slot=next(j for j,e in enumerate(b.r.entries)if e[:2]==(vs,ve));old=bytes(b.r.read(slot));oi=16+struct.unpack_from('>h',old,18)[0];meta=old[oi:oi+280];assert len(meta)==280
assert b.code[0x10fbe4:0x10fbf0]==bytes.fromhex('ffec00000096000100fa0002')
assert b.code[0x10fe30:0x10fe3c]==bytes.fromhex('fff6000000b4000100dc0002')
p=0x132cd0+struct.unpack_from('>H',b.code,0x132cd0+206)[0];assert b.code[p:p+2]==b'\1\3'
code,sym=object_text(Path(sys.argv[2]));ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,old[prof-base:prof-base+32],16);info=append(data,meta,16)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,max(0x1a0,struct.unpack_from('>I',old,prof-base+12)[0]),*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));vr=place(b,slot,data);struct.pack_into('>8I',b.code,ent,*vr,base,base+len(data),0,base+profile,0,0)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);Path(sys.argv[3]).write_bytes(b.r.data)
print(json.dumps({'slot':slot,'source':hashlib.sha256(src.read_bytes()).hexdigest(),'target':hashlib.sha256(b.r.data).hexdigest(),'modelsAndMusicMetadataPreserved':True,'fontSourceSequence':103,'font':3,'extraPerActorBytes':60,'camera':'native conversation shot inside chamber'},indent=2))
