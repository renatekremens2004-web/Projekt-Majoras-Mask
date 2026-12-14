"""Private in-memory actor installation in Graggle's test location; ROM is untouched."""
from pathlib import Path
from struct import unpack_from as u,pack_into,pack
import sys,json,hashlib,numpy as np
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/x) for x in ('layton','brundle-labor','doctor')]
from build_native import Builder,append,headers,write_scene,romio
from reader import place
source,overlay,out=map(Path,sys.argv[1:]);b=Builder(source.read_bytes());original=bytes(b.r.data);m=json.loads((overlay/'Tenna-Overlay.json').read_text());old8=b.r.entries[8][:2];container=bytearray(b.r.read(8));offset=append(container,(overlay/'Tenna-Overlay.bin').read_bytes(),16);vr=place(b,8,container,compress=False)
for n in range(0x2b2):
 at=0x109b20+n*32;a,z=u('>2I',b.code,at)
 if old8[0]<=a<z<=old8[1]:pack_into('>2I',b.code,at,a+vr[0]-old8[0],z+vr[0]-old8[0])
actor=m['suggestedActor'];pack_into('>8I',b.code,0x109b20+actor*32,vr[0]+offset,vr[0]+offset+m['overlayBytes'],m['vramBase'],m['vramBase']+m['overlayBytes'],0,m['vramBase']+m['profileOffset'],0,0)
# Only this temporary room actor is replaced, keeping the established QA route/camera.
sv=u('>2I',b.code,0x11e980+0x45*16);ss=next(n for n,e in enumerate(b.r.entries)if e[:2]==sv);s=bytearray(b.r.read(ss));rp=next(p&0xffffff for at,op,n,p in headers(s,2)if op==4);rv=u('>2I',s,rp+16);rs=next(n for n,e in enumerate(b.r.entries)if e[:2]==rv);r=bytearray(b.r.read(rs));count=0
for at,op,n,ptr in headers(r,3):
 if op!=1:continue
 for j in range(n):
  p=(ptr&0xffffff)+j*16
  if u('>H',r,p)[0]==0x53:pack_into('>H',r,p,actor);pack_into('>H',r,p+14,0);count+=1
assert count
for at,op,n,ptr in headers(s,2):
 if op==0:
  for j in range(n):pack_into('>3h',s,(ptr&0xffffff)+j*16+2,3840,15,-1420);pack_into('>h',s,(ptr&0xffffff)+j*16+10,0)
 if op==6:
  for j in range(n):s[(ptr&0xffffff)+j*2+1]=2
newroom=place(b,rs,r)
for at,op,n,p in headers(s,2):
 if op==4:pack_into('>2I',s,(p&0xffffff)+16,*newroom)
write_scene(b,0x45,place(b,ss,s));place(b,49,b.code,grow=False)
romio.repair_checksum(b.r.data);target=bytes(b.r.data);assert len(original)==len(target);indices=np.flatnonzero(np.frombuffer(original,dtype=np.uint8)!=np.frombuffer(target,dtype=np.uint8));runs=[];start=previous=int(indices[0])
for j in indices[1:]:
 j=int(j)
 if j-previous>16:runs.append((start,previous+1));start=j
 previous=j
runs.append((start,previous+1));patch=b'MMQA'+pack('<I',len(runs))+b''.join(pack('<II',a,z-a)+target[a:z]for a,z in runs);out.write_bytes(patch)
out.with_suffix('.json').write_text(json.dumps({'sourceSHA256':hashlib.sha256(original).hexdigest(),'privateFixtureSHA256':hashlib.sha256(target).hexdigest(),'memoryPatchBytes':len(patch),'temporaryActor':actor,'sourceROMUnmodified':True,'temporaryPlacementOnly':True,'scene':69,'room':2},indent=2)+'\n');print('MMQA',len(patch))
