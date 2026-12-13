"""Describe the isolated native teaching-scene fixture without editing production spawns."""
from pathlib import Path
from struct import unpack_from as u
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'brundle-labor'),str(T/'layton')]
from build_native import Builder,headers,get_command
source,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(source.read_bytes());scene=0x63;v=u('>2I',b.code,0x11e980+scene*16);slot=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=b.r.read(slot);report={'sourceSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'scene':scene,'sceneSlot':slot,'entrance':0xc030,'productionRomEdited':False,'savePreset':{'form':3,'inventoryOcarina':0,'inventoryDekuMask':255,'healingQuestBitClear':8192,'cycleSwitch0Set':True,'language':2},'sceneHeaders':[],'roomActors':[]}
for at,op,n,p in headers(s,2):
 report['sceneHeaders'].append({'offset':at,'command':op,'count':n,'pointer':p})
 if op==0:report['originalPlayerSpawns']=[u('>H6hH',s,(p&0xffffff)+j*16)for j in range(n)]
_,rooms,rp=get_command(s,0,4)
for i in range(rooms):
 rv=u('>2I',s,rp+i*8);rs=next(j for j,e in enumerate(b.r.entries)if e[:2]==rv);r=b.r.read(rs)
 for at,op,n,p in headers(r,3):
  if op==1:
   for j in range(n):
    row=u('>H6hH',r,(p&0xffffff)+j*16)
    if row[0]&0x7ff==0x1b5:report['roomActors'].append({'room':i,'roomSlot':rs,'entry':row})
(out/'fixture.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
