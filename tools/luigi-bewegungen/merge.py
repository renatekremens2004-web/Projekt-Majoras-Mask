from pathlib import Path
from struct import *
import sys
import numpy as np
sys.path.insert(0,'/workspace/Fortschritt-DEBUG')
import romio
from export_bps import BpsWriter,cumulative_patch
romio.DMA_OFFSET=0x1a8d0
source=Path('/tmp/business-fish/notebook.z64').read_bytes();r=romio.Rom(source);code=bytearray(r.read(49))
def u(d,a):return unpack_from('>I',d,a)[0]
def install(slot,actor,data):
 ranges=sorted((e[2],e[3] or e[2]+e[1]-e[0]) for i,e in enumerate(r.entries) if e[2]!=0xffffffff and i!=slot)
 left=r.entries[slot][2]
 right=next(a for a,b in ranges if a>left)
 if left+len(data)>right:
  merged=[]
  for a,b in ranges:
   if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
   else:merged.append((a,b))
  left=next(a for (_,a),(b,_) in zip(merged,merged[1:]) if b-a>len(data)+16 and not any(r.data[a:b]))
 left=(left+15)&~15
 v=(r.virtual_end+0xfff)&~0xfff;end=v+len(data);r.virtual_end=end
 r.entries[slot]=(v,end,left,0);pack_into('>4I',r.data,romio.DMA_OFFSET+16*slot,v,end,left,0)
 r.data[left:left+len(data)]=data
 table=0x109b20+actor*32
 pack_into('>II',code,table,v,end)
 pack_into('>I',code,table+12,u(code,table+8)+len(data))
 print('install',slot,hex(left),len(data),flush=True)
cap=Path('/tmp/luigi-cap/actor-cap.bin').read_bytes();install(167,0xa4,cap)
rr=romio.Rom(Path('/tmp/smooth/racers.z64').read_bytes())
for slot,actor in [(1574,0x1e5),(1575,0x1cb),(1576,0x1c6)]:install(slot,actor,rr.read(slot))
rf=romio.Rom(Path('/tmp/smooth/fish/test.z64').read_bytes());install(432,0x1c4,rf.read(432))
r.replace(49,code,reuse=True);romio.repair_checksum(r.data)
target=bytes(r.data);root=Path('/tmp/luigi-cap');(root/'test.z64').write_bytes(target)
# Group changed runs using NumPy so encoding a 64-MiB input stays quick.
a=np.frombuffer(source,dtype=np.uint8);b=np.frombuffer(target,dtype=np.uint8)
changed=np.flatnonzero(a!=b)
groups=np.split(changed,np.flatnonzero(np.diff(changed)>16)+1)
w=BpsWriter(len(source),len(target))
for g in groups:
 if not len(g):continue
 start,end=int(g[0]),int(g[-1])+1
 w.emit(0,start-w.position);w.literal(target[start:end])
w.emit(0,len(target)-w.position);patch=w.finish(source,target)
assert romio.apply_bps(source,patch)==target
(root/'Luigi-Muetze-und-fluessige-Bewegungen-Update.bps').write_bytes(patch)
# Offer one complete update from the original progress-debug V2 as well.
initial=Path('/tmp/Majoras-Merz-Fortschritt-DEBUG-V2.z64').read_bytes()
old=Path('/workspace/Projekt-Majoras-Merz/patches/Business-Fisch-und-Podracer-DEBUG-V2.bps').read_bytes()
full=cumulative_patch(initial,old,source,target)
(root/'Luigi-Muetze-und-fluessige-Bewegungen-DEBUG-V2.bps').write_bytes(full)
print('Update',len(patch),'full update',len(full))
