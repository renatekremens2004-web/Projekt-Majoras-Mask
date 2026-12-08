"""Check actual shipped geometry, retained DMA payloads and compiled MIPS states."""
from pathlib import Path
import sys,json
from struct import unpack_from,pack
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'doctor'),str(Path(__file__).resolve().parents[1]/'joko-klaas'),'/tmp/mm-tools']
from build import Builder
from unicorn import *
from unicorn.mips_const import *
base=Builder(Path(sys.argv[1]).read_bytes());root=Path(sys.argv[2]);new=Builder((root/'test.z64').read_bytes());m=json.loads((root/'metadata.json').read_text());data=new.r.read(1571)
changed=[i for i in range(len(base.r.entries))if base.r.entries[i][2]!=0xffffffff and base.r.read(i)!=new.r.read(i)]
assert changed==[0,2,41,46,49,1172,1173],changed
# DMA entry zero includes the checksum header; entry two contains the DMA table.
assert base.source[0:0x10]==new.source[0:0x10] and base.source[0x18:0x1a8d0]==new.source[0x18:0x1a8d0]
def messages(r):
 idx=r.read(46);bank=r.read(41);out={}
 for o in range(0,len(idx)-8,8):
  tid,kind,p,n=unpack_from('>HHI4xI',idx,o)
  if tid==0xffff:break
  out[tid]=(kind,bank[p&0xffffff:n&0xffffff])
 return out
oldmsg,newmsg=messages(base.r),messages(new.r)
assert newmsg.pop(0x2fff)[1][11:].startswith(b'Du ')
assert oldmsg==newmsg
print('PASS only checksum/DMA, code, message bank/index, shop scene and front room changed; every original message, actor and object payload preserved.')
assert m['room']['removedTriangles']>0 and m['room']['removedCollisionPolys']
assert max(m['grounding'][-1][k]for k in ['flyMinY'])==0
assert all(p['flyMinY']>=-0.01 for p in m['grounding'])
print('PASS corpse matrices never cross the floor; final lowest point equals floor; furniture visual and collision geometry removed together.')
info=m['actor']['info'];geo=info+unpack_from('>i',data,info)[0];poses=unpack_from('>I',data,info+8)[0]
assert geo+poses+98*512<len(data)
# Decode actual displaylists and reject accidental bone references beyond the eight buffers.
def cmds(at):
 while True:
  a,b=unpack_from('>2I',data,at);at+=8;yield a,b
  if a>>24==0xdf:return
bones=set();triangles=0;positions={j:set()for j in range(8)};bone=0
for a,b in cmds(geo+unpack_from('>I',data,info+4)[0]):
 if a>>24==0xde:
  for a,b in cmds(geo+(b&0xffffff)):
   if a>>24==0xda:bone=(b&0xffffff)//64;bones.add(bone)
   if a>>24==1:
    for j in range((a>>12)&255):positions[bone].add(unpack_from('>3h',data,geo+(b&0xffffff)+j*16))
   if a>>24==5:triangles+=1
   if a>>24==6:triangles+=2
assert bones==set(range(8)),bones
assert triangles==m['actor']['triangles']
worldBounds=[]
for pose in range(98):
 allv=[]
 for bone,vertices in positions.items():
  off=geo+poses+pose*512+bone*64;hi=unpack_from('>16h',data,off);lo=unpack_from('>16H',data,off+32);matrix=[((a<<16)|b)/65536 for a,b in zip(hi,lo)]
  vv=[[sum(matrix[col*4+row]*v[col]for col in range(3))+matrix[12+row]for row in range(3)]for v in vertices]
  if bone==7:
   assert min(v[1]for v in vv)/16>=-.125
   if pose==97:assert abs(min(v[1]for v in vv)/16)<.125
  allv.extend((85-v[2]/16,v[1]/16,60+v[0]/16)for v in vv)
 bounds=[[min(v[k]for v in allv),max(v[k]for v in allv)]for k in range(3)];worldBounds.append(bounds)
 assert bounds[0][0]>-132 and bounds[0][1]<132,bounds
 assert bounds[1][1]<156 and bounds[2][0]>-48 and bounds[2][1]<240,bounds
print('PASS all 98 serialized poses fit within room walls/ceiling; quantized corpse rests within 1/8 unit of floor.')
print('PASS eight serialized matrix indices fit actor-owned double buffers;',triangles,'render triangles.')
D=0x80400000;A=0x80500000;P=0x80502000;RET=0x80590000;STACK=0x805a0000
uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x1000000);uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
def wr(a,b):uc.mem_write(a&0x7fffffff,bytes(b))
def wi(a,n):wr(a,pack('>I',n&0xffffffff))
def ri(a):return unpack_from('>I',bytes(uc.mem_read(a&0x7fffffff,4)))[0]
wr(D,data);calls=[];accept=False
hooks=[0x800e1134,0x800e0fac,0x800e7bb8,0x800e26e8,0x800b3b14,0x800b8254,0x800b8364,0x8010bd58,0x80123894]
def hook(cpu,pc,n,arg):
 if pc==RET:cpu.emu_stop();return
 if pc in hooks:
  calls.append(pc);cpu.reg_write(UC_MIPS_REG_V0,int(accept)if pc==0x800b8254 else 1 if pc==0x8010bd58 else 0);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
def run(name):
 for reg,v in [(UC_MIPS_REG_A0,A),(UC_MIPS_REG_A1,P),(UC_MIPS_REG_A2,D+info),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,v)
 uc.emu_start(D+160+m['actor']['symbols'][name],RET,count=100000)
 assert uc.reg_read(UC_MIPS_REG_PC)==RET and uc.reg_read(UC_MIPS_REG_SP)==STACK
run('init')
for j in range(120):run('update')
assert ri(A+0x144)==0 and ri(A+0x148)==0
accept=True;run('update');accept=False;assert ri(A+0x144)==1;run('update');assert ri(A+0x144)==2
for j in range(120):run('update')
assert ri(A+0x144)==3 and ri(A+0x148)==120
for j in range(120):run('update')
assert ri(A+0x144)==3 and ri(A+0x148)==120
print('PASS shipped MIPS: idle does not activate; native interaction starts sequence; native script completion starts the opening; completed corpse remains settled.')

assert ri(P+0x1e5c)&0x80000000
run('init');assert ri(A+0x144)==3 and ri(A+0x148)==120
wi(P+0x1e5c,0);run('init');assert ri(A+0x144)==0
print('PASS dedicated shop cycle switch retains open/settled state on reentry; cleared cycle starts closed.')

from helpers import headers
lookup={e[:2]:i for i,e in enumerate(base.r.entries)if e[2]!=0xffffffff};roomSlots=set()
for scene in range(0x72):
 pair=unpack_from('>2I',base.code,0x11e980+scene*16)
 if pair not in lookup:continue
 sc=base.r.read(lookup[pair])
 for _,op,n,ptr in headers(sc,2):
  if op==4:
   for j in range(n):roomSlots.add(lookup[unpack_from('>2I',sc,(ptr&0xffffff)+j*8)])
for slot in roomSlots:
 rd=base.r.read(slot)
 for _,op,n,ptr in headers(rd):
  if op==1:
   for j in range(n):assert unpack_from('>H',rd,(ptr&0xffffff)+j*16)[0]&4095!=0x30,('reused actor ID',slot,j)
ranges=sorted((e[2],e[3]or e[2]+e[1]-e[0],j)for j,e in enumerate(new.r.entries)if e[2]not in(0,0xffffffff))
for left,right in zip(ranges,ranges[1:]):assert left[1]<=right[0],(left,right)
virtual=sorted((e[0],e[1],j)for j,e in enumerate(new.r.entries)if e[2]!=0xffffffff)
for left,right in zip(virtual,virtual[1:]):assert left[1]<=right[0],(left,right)
check=bytearray(new.source)
import romio
romio.repair_checksum(check);assert check==new.source
print('PASS new actor ID absent from',len(roomSlots),'original rooms; no physical/virtual file overlap; CIC checksum correct.')

before=bytearray(base.code);after=bytearray(new.code)
for off,size in [(0x109b20+0x30*32,32),(0x11e980+0xd*16,8)]+[(off,4)for off in[0xb2c9c-40,0xb2c9c+4,0xb2c9c-4,0xb2c9c]]:
 before[off:off+size]=after[off:off+size]=bytes(size)
assert before==after
print('PASS previous engine/gameplay code identical outside new actor, shop scene and German index references.')
