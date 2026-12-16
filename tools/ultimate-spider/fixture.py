"""Private test start in the real arena. Never applied to the production ROM."""
from pathlib import Path
from struct import unpack_from as u,pack_into
import sys,struct,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/p)for p in('layton','brundle-labor')]
from build_native import Builder,headers,write_scene,romio
from build import field_headers
from reader import place
src,dst,variant=sys.argv[1:4];variant=int(variant)
sc,room,pos=0x2d,0,(1100,-90,2400)
b=Builder(Path(src).read_bytes());vr=u('>2I',b.code,0x11e980+sc*16);ss=next(n for n,e in enumerate(b.r.entries)if e[:2]==vr);s=bytearray(b.r.read(ss))
for at,op,n,ptr in field_headers(s,2):
 p=ptr&0xffffff
 if op==0:
  for j in range(n):pack_into('>3h',s,p+16*j+2,*pos);pack_into('>h',s,p+16*j+10,-28100);pack_into('>H',s,p+16*j+14,0xdff)
 if op==6:s[p]=0;s[p+1]=room
# Existing laboratory entrance is a simple, already verified PAL entrance group.
ptr=u('>I',b.code,0x120400+8*12+4)[0]-0x800a5fe0;entry=u('>I',b.code,ptr)[0]-0x800a5fe0;pack_into('>BBH',b.code,entry,sc,0,0x0102)
write_scene(b,sc,place(b,ss,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data)
if '--memory-patch'in sys.argv[4:]:
 import numpy as np
 original=Path(src).read_bytes();target=bytes(b.r.data);assert len(original)==len(target);indices=np.flatnonzero(np.frombuffer(original,dtype=np.uint8)!=np.frombuffer(target,dtype=np.uint8));runs=[]
 if len(indices):
  start=previous=int(indices[0])
  for index in indices[1:]:
   index=int(index)
   if index-previous>16:runs.append((start,previous+1));start=index
   previous=index
  runs.append((start,previous+1))
 patch=b'MMQA'+struct.pack('<I',len(runs))+b''.join(struct.pack('<II',a,z-a)+target[a:z]for a,z in runs);Path(dst).write_bytes(patch)
 base=Builder(original);assert base.r.read(8)==b.r.read(8)and base.r.read(1565)==b.r.read(1565)and base.r.read(1332)==b.r.read(1332);assert base.code[0x132a40:0x133100]==b.code[0x132a40:0x133100]
 report={'productionSHA256':hashlib.sha256(original).hexdigest(),'testedFixtureSHA256':hashlib.sha256(target).hexdigest(),'memoryPatchSHA256':hashlib.sha256(patch).hexdigest(),'memoryPatchBytes':len(patch),'nativeRuntimeModelsAndAudioByteExact':True,'productionFileUnmodified':True};Path(dst).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
else:Path(dst).write_bytes(b.r.data)
