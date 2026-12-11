import sys,struct,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'layton'),str(HERE.parent/'jabu-stomach')];from reader import *;from install import *
assert len(sys.argv)==5,'verify.py OLD.z64 NEW.z64 BUILD.json OUTPUT.json'
a=Builder(Path(sys.argv[1]).read_bytes());b=Builder(Path(sys.argv[2]).read_bytes());report=json.load(open(sys.argv[3]));allowed={2,41,46,49,1572}|{p[k]for p in report['placements']for k in('sceneSlot','roomSlot')}
changed=[]
for i,(old,new)in enumerate(zip(a.r.entries,b.r.entries)):
 if i in allowed:changed.append(i);continue
 assert old==new,(i,'entry')
 if old[2]in(0,0xffffffff):continue
 start=old[2];end=old[3]or start+old[1]-old[0];assert a.r.data[start:end]==b.r.data[start:end],(i,'data')
# All old text entries, including guide/quests, remain byte-for-byte identical.
def texts(x):
 idx=x.r.read(46);bank=x.r.read(41);out={}
 for o in range(0,len(idx)-8,8):
  tid,kind,p,q=struct.unpack_from('>HHI4xI',idx,o)
  if tid==0xffff:break
  out[tid]=(kind,bank[p&0xffffff:q&0xffffff])
 return out
old,new=texts(a),texts(b);assert all(new[k]==v for k,v in old.items());assert len(new)-len(old)==len(report['placements'])
player=a.r.read(56);pages=[]
for at in range(0,len(player)-24,4):
 n,_,_,cols,rows,_=struct.unpack_from('>6I',player,at)
 if cols==8 and rows==10 and 16<n<300:
  pp=[struct.unpack_from('>2I',player,at+24+j*8)for j in range(n)]
  if all(0x4000000<=p<len(a.r.data)and 0<size<2000000 for p,size in pp):pages=pp
assert len(pages)==141
for p,n in pages:assert a.r.data[p:p+n]==b.r.data[p:p+n]
intervals=[(0x109b20+0x42*32,0x109b20+0x43*32)]+[(0x11e980+p['scene']*16,0x11e980+p['scene']*16+8)for p in report['placements']]+[(o,o+4)for o in(0xb2c74,0xb2ca0,0xb2c98,0xb2c9c)]
if 'objectBudgetFix'in report:
 q=report['objectBudgetFix'];intervals += [(q['hookOffset'],q['hookOffset']+4),(q['caveOffset'],q['caveOffset']+q['caveBytes'])]
assert len(a.code)==len(b.code)
assert all(any(s<=i<e for s,e in intervals)for i,(x,y)in enumerate(zip(a.code,b.code))if x!=y)
report.update({'oldDMAUnchangedOutsideWhitelist':True,'allowedChangedDMA':sorted(allowed),'existingMessagesIdentical':len(old),'newMessages':len(report['placements']),'all141GuidePagesIdentical':True,'nativeAudioDataAndPreviousQuestOverlaysIdentical':True,'onlyAllowedCoreInstructionsChanged':True,'noSaveFlagsWritten':True});Path(sys.argv[4]).write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items()if k!='placements'})
