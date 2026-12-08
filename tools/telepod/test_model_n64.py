"""Check roof join at N64 vertex precision and preserved game-side mechanics."""
from pathlib import Path
import sys,json,math
from struct import unpack_from
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'doctor'),str(HERE.parent/'joko-klaas')]
from build import Builder
oldroot=Path(sys.argv[1]);newroot=Path(sys.argv[2]);assets=Path(sys.argv[3]);pod=json.loads((assets/'pod.json').read_text())
roof=set();shell=set()
for name,tri in pod['triangles']:
 for p in tri:
  if abs(p[3]-63*16)<1e-4 and abs(math.hypot(p[2],p[4])-24*16)<1e-4:
   xyz=tuple(round(x)for x in p[2:5])
   if p[8]==2:roof.add(xyz)
   if p[8]==0:shell.add(xyz)
assert len(roof)==36 and shell<=roof,(len(roof),shell-roof)
assert len(shell)==36
print('PASS shell, lintel and dome share all 36 boundary positions at serialized vertex precision.')
oldm=json.loads((oldroot/'metadata.json').read_text());newm=json.loads((newroot/'metadata.json').read_text());a=Builder((oldroot/'test.z64').read_bytes()).r.read(1571);b=Builder((newroot/'test.z64').read_bytes()).r.read(1571)
assert a[160:oldm['actor']['profile']]==b[160:newm['actor']['profile']]
def pose(data,m,j):
 i=m['actor']['info'];geo=i+unpack_from('>i',data,i)[0];po=unpack_from('>I',data,i+8)[0];at=geo+po+j*512+7*64;return data[at:at+64]
assert all(pose(a,oldm,j)==pose(b,newm,j)for j in range(98))
assert oldm['room']==newm['room']
print('PASS compiled interaction/drawing code, all 98 fly matrices, placement and furniture/collision changes match the released version.')
