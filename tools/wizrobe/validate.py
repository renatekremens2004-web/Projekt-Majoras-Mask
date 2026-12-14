from pathlib import Path
from struct import unpack_from as u
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/p)for p in('layton','brundle-labor')]
from build_native import Builder
src,dst,out=map(Path,sys.argv[1:]);a,b=Builder(src.read_bytes()),Builder(dst.read_bytes());changed=[];unchanged=0
assert len(a.r.entries)==len(b.r.entries)
for n,e in enumerate(a.r.entries):
 if e[2]in(0,0xffffffff):continue
 if a.r.read(n)!=b.r.read(n):changed.append(n)
 else:unchanged+=1
assert set(changed)<={2,41,46,49,332},changed
ent=0x109b20+0x15d*32
allowed=[(ent,16),(0xb2c74,4),(0xb2ca0,4),(0xb2c98,4),(0xb2c9c,4)]
code=bytearray(a.code)
for at,n in allowed:code[at:at+n]=b.code[at:at+n]
assert code==b.code
old,new=a.r.read(332),b.r.read(332);fs=u('>I',old,len(old)-4)[0];nf=u('>I',new,len(new)-4)[0];assert fs==nf;ts,ds,rs,bs,nr=u('>5I',old,len(old)-fs)
assert new[:ts]==old[:ts]
profile=u('>I',a.code,ent+20)[0]-u('>I',a.code,ent+8)[0]
orig=bytearray(old[:-fs])
for at,n in[(profile+12,4),(profile+16,4),(profile+24,4)]:orig[at:at+n]=new[at:at+n]
assert new[:len(orig)]==orig
of,nftr=bytearray(old[-fs:]),bytearray(new[-nf:]);of[8:12]=nftr[8:12];assert of==nftr
# Every pre-existing German message must remain byte-for-byte identical.
def msgs(x):
 t,bank=x.r.read(46),x.r.read(41);r={}
 for at in range(0,len(t)-8,8):
  key,kind,s,e=u('>HHI4xI',t,at)
  if key==0xffff:break
  r[key]=(kind,bytes(bank[s&0xffffff:e&0xffffff]))
 return r
ma,mb=msgs(a),msgs(b)
for k,v in ma.items():assert mb[k]==v,hex(k)
assert len(mb)==len(ma)+5
r={'baseSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(dst.read_bytes()).hexdigest(),'unchangedDMAFiles':unchanged,'changedDMAFiles':changed,'allExistingRoomsModelsMusicAndNPCsByteExact':True,'allOldMessagesByteExact':True,'nativeWizrobeCombatCodeByteExact':True,'originalRelocationRecordsRetained':nr,'newTextIds':[f'0x{x:04X}'for x in mb.keys()-ma.keys()]}
out.write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
