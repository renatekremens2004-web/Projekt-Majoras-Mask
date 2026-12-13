"""Rename only the three existing German farmer/notebook entries."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,romio
from reader import place
from build_quest import write_core_and_bank
src,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());bank,table=b.r.read(41),b.r.read(46);content=bytearray();index=bytearray();changes=[]
for at in range(0,len(table)-8,8):
 tid,kind,s,end=u('>HHI4xI',table,at)
 if tid==0xffff:break
 msg=bytes(bank[s&0xffffff:end&0xffffff])
 if tid in(0x2144,0x216d,0x21da):
  assert b'Wawaluigi' in msg,(hex(tid),msg)
  msg=msg.replace(b'Wawaluigi',b'Wario');changes.append(tid)
 index+=pack('>HHI',tid,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
assert len(changes)==3
index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
for off,opcode,which in((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 val=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
 assert u('>I',b.code,off)[0]==opcode|val(before[which]);pack_into('>I',b.code,off,opcode|val(after[which]))
write_core_and_bank(b,content);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data);report={'changedGermanMessages':changes,'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest()};(out/'build.json').write_text(json.dumps(report,indent=2));print(report)
