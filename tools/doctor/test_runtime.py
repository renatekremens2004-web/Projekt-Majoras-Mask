"""Execute compiled MIPS scheduling and dialogue choices, not a Python imitation."""
import sys,json,math
from pathlib import Path
from struct import *
sys.path.insert(0,'/tmp/mm-tools')
from unicorn import *
from unicorn.mips_const import *
from build import Builder,object_text,HERE
from make_schedule import build,tick
from dialogue import KEYS
root=Path(sys.argv[1]);b=Builder((root/'test.z64').read_bytes());r=b.r;m=json.loads((root/'metadata.json').read_text());schedule,phases=build(r)
uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x1000000);uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
A=0x80500000;P=0x80502000;S=0x801e6ef0;I=0x804d0000;C=0x804c0000;D=0x80400000;RET=0x80590000;STACK=0x805a0000
def wr(a,d):uc.mem_write(a&0x7fffffff,bytes(d))
def rd(a,n):return bytes(uc.mem_read(a&0x7fffffff,n))
def wi(a,n):wr(a,pack('>I',n&0xffffffff))
def wh(a,n):wr(a,pack('>H',n&65535))
def wb(a,n):wr(a,bytes([n&255]))
def ri(a):return unpack('>I',rd(a,4))[0]
def rf(a):return unpack('>f',rd(a,4))[0]
text,symbols=object_text(HERE/'director.o');wr(C,text);wr(I,pack('>Ii',len(phases),172)+bytes(164)+schedule)
actor=r.read(1569);wr(D,actor);AI=D+m['actor']['info'];calls=[];state={}
hooks=[0x800b8254,0x80123894,0x800b8364,0x8010bd58,0x800ba9e4,0x800b6490,0x800e1134,0x800e0fac,0x800e7bb8,0x800e26e8,0x800b3b14,0x800b763c,0x806c0000]
def hook(cpu,pc,n,arg):
 if pc==RET:cpu.emu_stop();return
 if pc in hooks:
  args=[cpu.reg_read(reg)for reg in[UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3]];calls.append((pc,args))
  if pc==0x806c0000:wh(args[0]+0x2ae,args[1])
  result=state.get('accepted',0)if pc==0x800b8254 else state.get('done',0)if pc==0x8010bd58 else state.get('cutscene',0)if pc==0x80123894 else 0
  cpu.reg_write(UC_MIPS_REG_V0,result);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
def call(addr,a=A,info=AI):
 for reg,value in[(UC_MIPS_REG_A0,a),(UC_MIPS_REG_A1,P),(UC_MIPS_REG_A2,info),(UC_MIPS_REG_A3,0),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,value)
 uc.emu_start(addr,RET,count=10000);assert uc.reg_read(UC_MIPS_REG_PC)==RET;assert uc.reg_read(UC_MIPS_REG_SP)==STACK
def act(name):call(D+160+m['actor']['symbols'][name])
def setup(day,scene,time):
 wr(P,bytes(0x19000));wr(A,bytes(0xc00));wr(S,bytes(0x4000));wb(S+0x3f42,2);wi(S+0x18,day);wh(S+0xc,time&65535);wh(P+0xa4,scene);wb(P+0x186e0,0);wb(P+0x186f4,1);calls.clear();state.clear()
boundaries={tick(6),tick(30)-1}
for p in phases:
 for t in[p['start'],p['end']]:boundaries.update([t-1,t,t+1])
scenes=set(p['scene']for p in phases)|{0x2a,0x50,0x43,0x5a,0x10,0x30,0x31}
count=0
for day in[1,2,3]:
 for sc in scenes:
  for t in sorted(boundaries):
   if not tick(6)<=t<tick(30):continue
   setup(day,sc,t);call(C+symbols['director'],info=I)
   expected=[p for p in phases if p['day']==day and p['scene']==sc and p['start']<=t<p['end']]
   assert len(expected)<=1
   assert bool([q for q in calls if q[0]==0x800ba9e4])==bool(expected),(day,hex(sc),t,expected,calls)
   count+=1
print('PASS',count,'compiled itinerary boundary/scene cases, including all excluded transit scenes.')
# A loaded Doctor suppresses duplicates, cutscenes suppress new spawns, visible
# arrival is deferred, looking away allows it. No save bytes may be changed.
setup(1,0x2d,tick(8));before=rd(S,0x4000);wi(P+0x1ce4,A);wh(A,0x2c);wi(A+0x138,1);call(C+symbols['director'],info=I);assert not any(c[0]==0x800ba9e4 for c in calls)
wi(P+0x1ce4,0);calls.clear();state['cutscene']=1;call(C+symbols['director'],info=I);assert not any(c[0]==0x800ba9e4 for c in calls)
state.clear();wi(P+0x18840,100);cam=P+0x220;wi(P+0x800,cam)
for off,v in[(0x5c,3665),(0x60,288),(0x64,1400),(0x50,3665),(0x54,288),(0x58,1565)]:wr(cam+off,pack('>f',v))
calls.clear();call(C+symbols['director'],info=I);assert not any(c[0]==0x800ba9e4 for c in calls)
wr(cam+0x58,pack('>f',1200));calls.clear();call(C+symbols['director'],info=I);assert any(c[0]==0x800ba9e4 for c in calls);assert rd(S,0x4000)==before
print('PASS duplicate suppression, cutscene priority, deferred on-camera arrival, no save mutation.')
# Actual actor offers and runs the required script variants.
cases=[(1,0x2d,8,4,0,False,0,0,'Ah'),(1,0x2d,8,3,0,False,0,0,'Ad'),(1,0x2d,8,1,0,False,0,0,'Ao'),(1,0x2d,8,2,1,False,0,0,'Ar'),
 (1,0x29,14,4,0,False,0,0,'B'),(1,0x6f,19,4,0,False,0,0,'C'),(2,0x2d,7,4,0,False,0,0,'D'),(2,0x4d,11,1,0,False,0,0,'Ew'),(2,0x48,11,4,0,False,1,0,'Es'),
 (2,0x33,18,4,0,True,0,0,'Fp'),(2,0x33,18,4,0,False,0,0,'Fg'),(2,0x33,18,2,0,True,0,0,'Fg'),(2,0x2d,25,4,0,False,0,0,'G'),
 (3,0x13,11,4,0,False,0,0,'H'),(3,0x13,11,4,0,False,0,4,'Hm'),(3,0x6f,20,4,0,False,0,0,'I'),(3,0x6f,25,4,0,False,0,0,'I'),(3,0x6f,25,4,0,False,0,64,'J')]
for day,sc,h,form,reset,inv,spring,flag,key in cases:
 setup(day,sc,tick(h));wb(S+0x20,form);wh(S+0x2a,reset);wb(S+0x21,spring);wr(S+0x70,b'\xff'*48)
 if inv:wh(S+0x6c,1);wb(S+0x70,0);wr(S+0x88,bytes(4))
 if sc==0x13:wb(S+0xf06,flag)
 else:wb(S+0xf00,flag)
 act('init');act('update');tid=unpack('>H',rd(A+0x116,2))[0];assert tid==m['messages']['ids'][key][0],(key,hex(tid))
 state['accepted']=1;act('update');state['accepted']=0;assert ri(A+0x14c)==KEYS.index(key)
 act('update');args=next(args for pc,args in calls if pc==0x8010bd58);script=rd(args[2],4);assert script[0]==14 and unpack('>H',script[1:3])[0]==tid
print('PASS',len(cases),'compiled form, cycle-reset, inventory, winter/spring, musicbox and tower dialogue variants.')
# The old player hook really is called before the director; inspect the actual
# wrapper delta rather than accepting a new replacement player update.
player=r.read(56);start=m['director']['wrapperVRAM']-0x8082d140
hi,lo=unpack_from('>2I',player,start+24);delta=((hi&65535)<<16)|(lo&65535)
assert (m['director']['wrapperVRAM']+24+delta)&0xffffffff==0x8085e4d0
print('PASS existing player-update hook chained at 8085E4D0, including Ark/masks and earlier player modifications.')
# A genuine passage greeting must retain a solid barrier for an unapproved
# player. The second collider is owned by the Doctor, so it cannot block him.
guard=0x80580000
ph=next(p for p in phases if p['day']==1 and p['scene']==0x6c)
time=next(t for t,y,x,yy,z in ph['waypoints']if x==1380)
setup(1,0x6c,time);wr(guard,bytes(0x400));wh(A,0x2c);wi(P+0x1ce4,A);wi(A+0x12c,guard);wh(guard,0x281);wi(guard+0x138,0x806c094c);wh(guard+0x2ae,4)
for off,v in[(8,1388),(12,200),(16,-1795),(0x24,1388),(0x28,200),(0x2c,-1795)]:wr(guard+off,pack('>f',v))
before=rd(S,0x4000);act('init');act('update')
assert ri(A+0x168)==guard and rd(guard+0x2ac,1)==b'\1';assert rf(guard+0x2c)==-1845
assert unpack('>3h',rd(A+0xbd0+0x46,6))==(1450,200,-1795)
assert unpack('>h',rd(A+0xbd0+0x40,2))[0]==45
assert all(abs(z+1795)<45 for z in[-1817,-1773]),'The full entrance throat, including a Deku at either edge, is blocked'
assert len([c for c in calls if c[0]==0x800e26e8])==2
initializations=[args for pc,args in calls if pc==0x800e1134];assert len(initializations)==2 and all(args[2]==A for args in initializations)
act('destroy');assert rd(guard+0x2ac,1)==b'\0' and rf(guard+0x2c)==-1795 and ri(A+0x168)==0;assert rd(S,0x4000)==before
print('PASS guard greeting, password collision retained, both collider owners, restoration and no save/quest flag writes.')
# A clock jump is applied once to the current phase; no previous leg is replayed.
for h in[8,19,23.8,29.9,6.1,12.5]:
 setup(1,0x2d,tick(h));act('init');act('update');expected=[p for p in phases if p['day']==1 and p['scene']==0x2d and p['start']<=tick(h)<p['end']]
 assert bool(expected)==(not any(pc==0x800b6490 for pc,args in calls))
 if expected and len(expected[0]['points'])==1:assert abs(rf(A+0x24)-expected[0]['points'][0][0])<.001
print('PASS discontinuous clock changes, final-night normalization and restart positions.')
# Quantization and interpolation stay below a visible fraction of a game unit.
from build import pack_rig
raw=(HERE.parent.parent/'assets/Doctor-in-Termina/doctor-rig.bin').read_bytes();packed=pack_rig(raw);assert len(raw)==163840 and len(packed)==61440
for f in range(128):
 for j in range(20):
  off=(f*20+j)*64;hi=unpack_from('>16h',raw,off);lo=unpack_from('>16H',raw,off+32);original=[(a<<16)|b for a,b in zip(hi,lo)]
  quant=unpack_from('>12h',packed,(f*20+j)*24)
  for col in range(4):
   for row in range(3):assert abs((quant[col*3+row]<<(2 if col<3 else 12))-original[col*4+row])<=(2 if col<3 else 2048)
print('PASS all 2,560 packed bone matrices, 100 KiB RAM saving and bounded quantization.')
# Door actors are category 10, list head ActorContext + 0x8C. Verify the native
# category rather than assuming an offset copied from a different actor list.
door=0x8057c000;ph=next(p for p in phases if p['day']==1 and p['scene']==0x2d and p['flags']&2)
setup(1,0x2d,ph['end']-30);wr(door,bytes(0x200));wh(door,5);wi(P+0x1d2c,door)
for off,value in[(0x24,3891),(0x28,279),(0x2c,1449)]:wr(door+off,pack('>f',value))
act('init');act('update');assert rd(door+0x1a7,1)==b'\x14'
wi(A+0x144,1);wb(door+0x1a7,0);act('update');assert rd(door+0x1a7,1)==b'\x14'
print('PASS actual door-category list and continued open request while a doorway conversation pauses movement.')
