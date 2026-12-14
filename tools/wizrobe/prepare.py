"""Safely unpack supplied FBX archives and extract Wizrobe's native rest pose."""
from pathlib import Path
from struct import unpack_from as u
import sys,json,zipfile
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/p)for p in('layton','brundle-labor')]
from build_native import Builder
rom,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
def extract(p,dst):
 with zipfile.ZipFile(p)as z:
  for n in z.namelist():assert not Path(n).is_absolute() and '..'not in Path(n).parts
  z.extractall(dst)
for p in (T/'wizrobe/assets').glob('*.zip'):
 dst=out/p.stem;extract(p,dst)
 for nested in list(dst.rglob('*.zip')):extract(nested,nested.parent/'extracted')
b=Builder(rom.read_bytes());vr=u('>2I',b.code,0x11d420+0x178*8);slot=next(n for n,e in enumerate(b.r.entries)if e[:2]==vr);d=b.r.read(slot)
ptr,count,dl=u('>IB3xB',d,0xb320);ptr&=0xffffff;assert count==19
limbs=[]
for j in range(count):
 p=u('>I',d,ptr+j*4)[0]&0xffffff;x,y,z,ch,si,display=u('>3hBBI',d,p);limbs.append({'xyz':[x,y,z],'child':ch,'sibling':si,'dl':display})
parents=[-1]*count
for j,l in enumerate(limbs):
 c=l['child']
 while c!=255:parents[c]=j;c=limbs[c]['sibling']
def frames(p):
 n,data,idx,static=u('>H2xIIH',d,p);data&=0xffffff;idx&=0xffffff
 return [[[u('>h',d,data+2*(v if v<static else v+f))[0]for v in u('>3H',d,idx+j*6)]for j in range(count+1)]for f in range(n)]
anims={n:frames(p)for n,p in [('Idle',0x66c0),('Dance',0x2458),('Run',0x25f0)]}
(out/'audit').mkdir(exist_ok=True);(out/'audit/native-skeleton.json').write_text(json.dumps({'limbs':limbs,'parents':parents,'animations':anims}))
print('Native skeleton:',count,'limbs; original dance:',len(anims['Dance']),'frames')
