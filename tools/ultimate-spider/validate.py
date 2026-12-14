"""Check cumulative base preservation and every alternate Field room actor list."""
from pathlib import Path
from struct import unpack_from as u
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/p)for p in('brundle-labor','layton','doctor')]
from build_native import Builder
from build import field_headers
base,target,out=map(Path,sys.argv[1:]);a=Builder(base.read_bytes());b=Builder(target.read_bytes());changed=[];same=0
for slot in range(len(a.r.entries)):
 x=a.r.read(slot);y=b.r.read(slot)
 if x==y:same+=1
 else:changed.append(slot)
assert set(changed)<={0,2,8,49,1331,1332},changed
assert b.r.read(8).startswith(a.r.read(8))
x=a.r.read(0);y=b.r.read(0);assert x[:0x10]==y[:0x10] and x[0x18:]==y[0x18:]
x=a.r.read(1332);y=b.r.read(1332);ha=list(field_headers(x,3));hb=list(field_headers(y,3));lists=0
for (o,op,n,p),(oo,opp,nn,pp) in zip(ha,hb):
 assert (o,op)==(oo,opp)
 if op==1:
  old=x[p&0xffffff:(p&0xffffff)+n*16];new=y[pp&0xffffff:(pp&0xffffff)+nn*16]
  assert nn==n+1 and new[:-16]==old and u('>H',new,len(old))[0]==0x56;lists+=1
 else:assert x[o:o+8]==y[oo:oo+8]
assert lists==10,lists
# Existing shared overlays: physical relocation, byte-identical data and actor profiles.
old8=a.r.entries[8];new8=b.r.entries[8];relocated=0
for actor in range(0x2b2):
 at=0x109b20+actor*32;v,z=u('>2I',a.code,at)
 if old8[0]<=v<z<=old8[1]:
  vv,zz=u('>2I',b.code,at);assert (vv-new8[0],zz-new8[0])==(v-old8[0],z-old8[0]);assert a.code[at+8:at+32]==b.code[at+8:at+32];relocated+=1
# Every existing audio sequence table entry remains byte-exact in the shipped ROM.
assert a.code[0x132ef0:0x1338f0]==b.code[0x132ef0:0x1338f0]
report={'baseSHA256':hashlib.sha256(base.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(target.read_bytes()).hexdigest(),'unchangedDMAFiles':same,'changedDMAFiles':changed,'allOtherScenesNPCsModelsMessagesAndMusicByteExact':True,'existingSharedActorContainerPrefixByteExact':True,'existingSharedActorProfilesPreserved':relocated,'fieldAlternateActorListsPreserved':lists,'sequenceTablesByteExactAtRest':True};out.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
