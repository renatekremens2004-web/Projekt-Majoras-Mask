"""Verify cumulative preservation, fixed get-item capacity and native flag usage."""
from pathlib import Path
from struct import unpack_from as u
import sys,hashlib,json
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder
base,target=map(Path,sys.argv[1:3]);a,b=Builder(base.read_bytes()),Builder(target.read_bytes())
allowed={1186,1187,2,8,41,46,49,56,673,674,1351,1352,1353,1354,1390,1391,1396,1398,1399,1478,1479};changed=[];preserved=0
from build_native import headers
for sid,room in [(0x13,0),(0x45,1)]:
 vr=u('>2I',a.code,0x11e980+sid*16);ss=next(j for j,e in enumerate(a.r.entries)if e[:2]==vr);scene=a.r.read(ss);rp=next(p&0xffffff for _,op,_,p in headers(scene,2)if op==4);rv=u('>2I',scene,rp+room*8);rs=next(j for j,e in enumerate(a.r.entries)if e[:2]==rv);allowed.update((ss,rs))
for j in range(len(a.r.entries)):
 x,y=a.r.entries[j],b.r.entries[j]
 if x[2]in(0,0xffffffff):continue
 if j in allowed:changed.append(j);continue
 if x==y:
  end=x[3]or x[2]+x[1]-x[0]
  assert a.r.data[x[2]:end]==b.r.data[x[2]:end],('raw file changed',j)
 else:assert a.r.read(j)==b.r.read(j),('decoded file changed',j)
 preserved+=1
old=a.r.read(8);assert b.r.read(8)[:len(old)]==old
p,q=a.r.read(56),b.r.read(56);start=190884+43*6
assert p[:start]==q[:start]and p[start+6:]==q[start+6:]
assert q[start:start+6]==bytes.fromhex('31a0122c001e')
v=u('>2I',b.code,0x11d420+0x1e*8);assert 0<v[1]-v[0]<=8192
reserve=134206960;assert a.r.data[reserve:]==b.r.data[reserve:]
ab=a.r.entries[3][2];bb=b.r.entries[3][2];e=0x132a40+11*16
oldOff,oldN=u('>2I',a.code,e);newOff,newN=u('>2I',b.code,e);f=a.r.data[ab+oldOff:ab+oldOff+oldN];g=b.r.data[bb+newOff:bb+newOff+newN]
assert f[:28]==g[:28]and f[40:]==g[40:len(f)]
assert a.code[0x132ef0:0x1336f0]==b.code[0x132ef0:0x1336f0]
result={'baseSHA256':hashlib.sha256(a.source).hexdigest(),'targetSHA256':hashlib.sha256(b.source).hexdigest(),'unchangedDMAFiles':preserved,'modifiedDMAFiles':changed,'oldSharedOverlaysRetainedExactly':True,'playerChangedOnlyUnusedGI2CEntry':True,'getItemObjectBytes':v[1]-v[0],'getItemCapacityBytes':8192,'existingFont11ProgramsRetained':True,'existingSequenceRowsRetained':True,'reservedArchiveRetainedExactly':True}
print(json.dumps(result,indent=2));Path(sys.argv[3]).write_text(json.dumps(result,indent=2))
