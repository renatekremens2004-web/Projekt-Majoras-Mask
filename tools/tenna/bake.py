"""Compile Tenna's prepared rig to a lit F3DEX2 mesh and fixed-point pose bank."""
from pathlib import Path
from struct import pack
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'doctor'));import mesh
rig,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);data=json.loads((rig/'rigged.json').read_text());bones=len(data['bones'])
groups={('Tenna',str(rig/p['texture'])):p['triangles'] for p in data['parts']}
raw,display,report=mesh.convert(groups,True,bone_count=bones,texture_sizes={'Tenna':(128,128)})
raw=bytearray(raw);raw.extend(bytes(-len(raw)%16));pose=len(raw);clips={};cursor=0
for name in ['Idle','Walk','Talk']:
 frames=data['animations'][name];clips[name]={'startFrame':cursor,'frames':len(frames)};cursor+=len(frames)
 for frame in frames:
  assert len(frame)==bones
  for matrix in frame:
   values=[round(matrix[row][col]*(16384 if col<3 else 16)) for col in range(4) for row in range(3)]
   assert all(-32768<=x<32768 for x in values)
   raw.extend(pack('>12h',*values))
(out/'Tenna.bin').write_bytes(raw);report.update(name='Tenna',format='F3DEX2 opaque lit RGBA16, segmented mesh 0B / matrices 0C',display=display,poses=pose,bones=bones,boneNames=data['bones'],clips=clips,totalPoseFrames=cursor,heightWorld=100,sourceTriangles=data['sourceTriangles'],bytes=len(raw),bankSHA256=hashlib.sha256(raw).hexdigest(),actorScale=1/16,animationFPS=16,usesNativeLighting=True,sourceRigRetained=True,placement=None)
(out/'Tenna.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
