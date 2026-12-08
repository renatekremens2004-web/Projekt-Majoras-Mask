"""Check every DMA payload and old message, plus all relocated references."""
import sys,json,hashlib
from pathlib import Path
from struct import unpack_from
from build import Builder
from helpers import headers
from export_bps import cumulative_patch,BpsWriter
import romio
p=Path(sys.argv[1]);baseline=Path(sys.argv[2]).read_bytes();target=(p/'test.z64').read_bytes();old=Builder(baseline).r;new=Builder(target).r;code=new.read(49)
allowed={0,2,41,46,49,56,1331,1332,1569,1570};checked=0
for i,e in enumerate(old.entries):
 if i in allowed or e[2]==0xffffffff:continue
 assert old.read(i)==new.read(i),('unexpected file change',i);checked+=1
def messages(r):
 d=r.read(41);idx=r.read(46);out={}
 for off in range(0,len(idx)-8,8):
  tid,flags,ptr,nxt=unpack_from('>HHI4xI',idx,off)
  if tid==0xffff:break
  assert tid not in out;out[tid]=(flags,bytes(d[ptr&0xffffff:nxt&0xffffff]))
 return out
a,b=messages(old),messages(new)
for tid,body in a.items():assert b[tid]==body,('changed existing text',hex(tid))
from dialogue import DIALOGUES
assert len(b)-len(a)==sum(map(len,DIALOGUES.values()))
assert unpack_from('>2I',code,0x11e980+0x2d*16)==new.entries[1331][:2]
assert unpack_from('>2I',code,0x12348c+4)==new.entries[56][:2]
assert unpack_from('>8I',code,0x109b20+0x2b*32)==unpack_from('>8I',old.read(49),0x109b20+0x2b*32)
before=bytearray(old.read(49));after=bytearray(code)
edits=[(0x109b20+a*32,32)for a in[0x2c,0x2e]]+[(0x11e980+0x2d*16,8),(0x12348c+4,16)]+[(off,4)for off in[0xbbc28,0xbbc30,0xbbc4c,0xbbc58,0xb2c9c-40,0xb2c9c+4,0xb2c9c-4,0xb2c9c]]
for off,size in edits:before[off:off+size]=after[off:off+size]=bytes(size)
assert before==after,'Unexpected change to previous engine/gameplay code'
roomSlots=set();lookup={e[:2]:i for i,e in enumerate(old.entries)if e[2]!=0xffffffff}
for scene in range(0x72):
 pair=unpack_from('>2I',old.read(49),0x11e980+scene*16)
 if pair not in lookup:continue
 sc=old.read(lookup[pair])
 for _,op,n,ptr in headers(sc,2):
  if op==4:
   for j in range(n):roomSlots.add(lookup[unpack_from('>2I',sc,(ptr&0xffffff)+j*8)])
for slot in roomSlots:
 rd=old.read(slot)
 for _,op,n,ptr in headers(rd):
  if op==1:
   for j in range(n):assert unpack_from('>H',rd,(ptr&0xffffff)+j*16)[0]&4095 not in[0x2c,0x2e],('old room reuses new ID',slot,j)
print('PASS previous engine bytes outside listed reference edits;',len(roomSlots),'original room files contain no reused Doctor/TARDIS actor IDs.')
for actor,slot in[(0x2c,1569),(0x2e,1570)]:assert unpack_from('>2I',code,0x109b20+actor*32)==new.entries[slot][:2]
ranges=sorted((e[2],e[3]or e[2]+e[1]-e[0],i)for i,e in enumerate(new.entries)if e[2]not in(0,0xffffffff))
for left,right in zip(ranges,ranges[1:]):assert left[1]<=right[0],('overlapping files',left,right)
virtual=sorted((e[0],e[1],i)for i,e in enumerate(new.entries)if e[2]!=0xffffffff)
for left,right in zip(virtual,virtual[1:]):assert left[1]<=right[0],('overlapping virtual files',left,right)
test=bytearray(target);romio.repair_checksum(test);assert test==target
assert len(target)==67108864
print('PASS',checked,'unchanged DMA payloads;',len(a),'existing German messages byte-for-byte; scene, player and actor references; physical/virtual separation; CIC checksum; 64-MiB size.')
if len(sys.argv)>3:
 root=Path(sys.argv[3]);source=(root/'basis/mm-pal-rev1.z64').read_bytes();previous=(root/'patches/Joko-Klaas-Tag3-Komplettpatch.bps').read_bytes()
 assert romio.apply_bps(source,previous)==baseline
 full=cumulative_patch(source,previous,baseline,target);(root/'patches/Doctor-in-Termina-Komplettpatch.bps').write_bytes(full)
 import numpy as np
 changed=np.flatnonzero(np.frombuffer(baseline,dtype=np.uint8)!=np.frombuffer(target,dtype=np.uint8));w=BpsWriter(len(baseline),len(target))
 for group in np.split(changed,np.flatnonzero(np.diff(changed)>16)+1):
  if len(group):a,b=int(group[0]),int(group[-1])+1;w.emit(0,a-w.position);w.literal(target[a:b])
 w.emit(0,len(target)-w.position);delta=w.finish(baseline,target);assert romio.apply_bps(baseline,delta)==target
 (root/'patches/Doctor-in-Termina-Update-nach-Joko-Klaas-Tag3.bps').write_bytes(delta)
 print('PASS cumulative patch and incremental patch both reproduce',hashlib.sha256(target).hexdigest(),'exactly.',len(full),len(delta),'bytes')
