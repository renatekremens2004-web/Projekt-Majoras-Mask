"""Verify the retry extension against the previous cumulative encore build."""
from pathlib import Path
from struct import unpack_from as u
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder
previous,target,out=map(Path,sys.argv[1:]);old=Builder(previous.read_bytes());new=Builder(target.read_bytes())
changed=[i for i in range(len(old.r.entries))if old.r.read(i)!=new.r.read(i)]
assert set(changed)=={0,2,41,46,49,418},changed
c=bytearray(new.code)
for off,n in [(0x109b20+0x1b5*32,32)]+[(x,4)for x in(0xb2c74,0xb2ca0,0xb2c98,0xb2c9c)]:c[off:off+n]=old.code[off:off+n]
assert c==old.code
assert old.r.read(418)[:9024]==new.r.read(418)[:9024]
def texts(b):
 t=b.r.read(46);bank=b.r.read(41);r={}
 for at in range(0,len(t)-8,8):
  k,kind,s,end=u('>HHI4xI',t,at)
  if k==65535:break
  r[k]=(kind,bank[s&0xffffff:end&0xffffff].rstrip(b'\0'))
 return r
before,after=texts(old),texts(new)
assert all(after[k]==v for k,v in before.items())
assert set(after)-set(before)=={0x2f8d,0x2f8e}
r={'changedDMA':changed,'allPreviousMessagesUnchanged':True,'newMessages':[0x2f8d,0x2f8e],'allOriginalMusicAndBanksUnchanged':True,'previousActorPrefixUnchanged':True,'targetSHA256':hashlib.sha256(new.r.data).hexdigest()}
out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
