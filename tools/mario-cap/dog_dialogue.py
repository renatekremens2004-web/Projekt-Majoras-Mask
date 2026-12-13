"""German thoughts of the Swamp Spider House dog; all other dogs retained."""
from pathlib import Path
from struct import pack,unpack_from as u
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,romio
from reader import place
from build_quest import write_core_and_bank
src,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());bank,table=b.r.read(41),b.r.read(46);content=bytearray();index=bytearray();changed=[]
for at in range(0,len(table)-8,8):
 tid,kind,s,end=u('>HHI4xI',table,at)
 if tid==0xffff:break
 msg=bytes(bank[s&0xffffff:end&0xffffff])
 if tid in(0x91c,0x91e):msg=msg[:11]+b'Wuff Wuff!\x11Ich muss den Pinken fangen\x11Wuff!\xbf';changed.append(tid)
 index+=pack('>HHI',tid,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
index+=pack('>HHI',0xffff,0,0x07000000|len(content));assert changed==[0x91c,0x91e];place(b,46,index,grow=False,compress=False);write_core_and_bank(b,content);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data);report={'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'messages':changed,'nativePickupAndTruthMaskConditionRetained':True,'otherDogMessagesRetained':True};(out/'build.json').write_text(json.dumps(report,indent=2));print(report)
