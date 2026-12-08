import sys,json
from pathlib import Path
from struct import *
sys.path.insert(0,'/tmp/mm-tools')
ROOT=Path(sys.argv[1])if len(sys.argv)>1 else Path('/tmp/jokla')
import romio
from unicorn import *
from unicorn.mips_const import *
romio.DMA_OFFSET=0x1a8d0
r=romio.Rom((ROOT/'test.z64').read_bytes());d=r.read(1568);m=json.loads((ROOT/'metadata.json').read_text())
JA=0x80400000;ACT=0x80500000;OTHER=0x80500400;PLAY=0x80501000;SAVE=0x801e6ef0;RETURN=0x80550000;STACK=0x80560000
uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x1000000)
def wr(a,d):uc.mem_write(a&0x7fffffff,bytes(d))
def rd(a,n):return bytes(uc.mem_read(a&0x7fffffff,n))
def wi(a,n):wr(a,pack('>I',n&0xffffffff))
def ri(a):return unpack('>I',rd(a,4))[0]
wr(JA,d);state={};calls=[]
def hook(cpu,pc,n,arg):
 if pc==RETURN:cpu.emu_stop();return
 if pc in [0x800b8254,0x80123894,0x800b8364,0x8010bd58,0x800ba9e4,0x800df888,0x8013e578,0x806c0000]:
  args=[cpu.reg_read(reg)for reg in[UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3]];calls.append((pc,args))
  if pc==0x806c0000:wr(args[0]+0x2ae,pack('>H',args[1]))
  if pc==0x800df888:wr(args[0]+0x142,pack('>H',args[1]&65535))
  result=state.get('accepted',0)if pc==0x800b8254 else state.get('done',0)if pc==0x8010bd58 else 0
  cpu.reg_write(UC_MIPS_REG_V0,result);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
def call(name,actor=ACT):
 for reg,value in[(UC_MIPS_REG_A0,actor),(UC_MIPS_REG_A1,PLAY),(UC_MIPS_REG_A2,JA+m['info']),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RETURN)]:uc.reg_write(reg,value)
 uc.emu_start(JA+160+m['symbols'][name],RETURN,count=3000)
 assert uc.reg_read(UC_MIPS_REG_PC)==RETURN
 assert uc.reg_read(UC_MIPS_REG_SP)==STACK
ASTRO_BOUND=[int(x)for x in __import__('re').findall(r'ASTRO_ENTRY[01] (\d+)',(Path(__file__).parent/'schedule_day3.h').read_text())]
count=0
for loc in range(15):
 for role in range(2):
  for day in[1,2,3]:
   for time in[0,0x3fff,0x4000,28672,31187,31188,31217,31218,31402,31403,31447,31448,32084,32085,32130,32131,32721,32722,32744,32745,38228,38229,39844,39845,39867,39868,*[v+d for v in ASTRO_BOUND for d in[-1,0,1]],0x7fff,0x8000,0xbfff,0xc000,0xffff]:
    for launched in[0,0x20]:
     for lang in[0,2]:
      wr(ACT,bytes(0x160));wr(ACT+0x1c,pack('>H',loc*2+role));wr(SAVE+0x18,pack('>I',day));wr(SAVE+0xc,pack('>H',time));wr(SAVE+0xf5b,bytes([launched]));wr(SAVE+0x3f42,bytes([lang]));call('init');call('update')
      visible=day==1 and lang==2 and loc<5 and [not launched and 0x4000<=time<(31218 if role else 31188),bool(launched),not launched and (32745 if role else 32722)<=time<0xc000,not launched and(time<0x4000 or time>=0xc000),not launched and 0x4000<=time<(32745 if role else 32722)][loc if loc<5 else 0]
      if day==2 and lang==2:
       night=time<0x4000 or time>=0xc000
       visible=(loc==5 and launched and not night)or(loc==6 and launched and night)or(loc==7 and not launched and not night)or(loc==8 and not launched and night)
      if day==3 and lang==2:
       night=time<0x4000 or time>=0xc000
       limit=39868 if role else 39845
       visible=(loc==9 and launched and not night)or(loc==10 and launched and night)or(loc==11 and not launched and not night and time<limit)or(loc==12 and not launched and not night and time>=(ASTRO_BOUND[role]))or(loc==13 and not launched and night)or(loc==14 and not launched and not night and limit<=time<(ASTRO_BOUND[role]))
      assert bool(ri(ACT+0x13c))==visible,(loc,role,day,time,launched,lang)
      count+=1
# Partner lock, mask timing, native bomb call once, both launched, conversation closes.
for role in range(2):
 for a,ro in[(ACT,role),(OTHER,role^1)]:
  wr(a,bytes(0x160));wr(a,pack('>H',0x2b));wr(a+0x1c,pack('>H',ro));call('init',a)
 wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER);wi(SAVE+0x18,1);wr(SAVE+0xc,pack('>H',0x6000));wr(SAVE+0x3f42,b'\x02');wr(SAVE+0xf5b,b'\x00')
 state['accepted']=1;call('update');state['accepted']=0;assert ri(ACT+0x144)==1 and ri(OTHER+0x150)==ACT
 wi(ACT+0x148,15);call('update');assert ri(ACT+0x154)==role and ri(OTHER+0x154)==(role^1)
 call('launch_cb');calls.clear()
 for tick in range(65):call('update');call('update',OTHER)
 assert sum(pc==0x800ba9e4 for pc,args in calls)==1
 assert rd(SAVE+0xf5b,1)==b'\x20';assert ri(ACT+0x14c)==65
 state['done']=1;call('update');state['done']=0
 assert ri(ACT+0x144)==ri(OTHER+0x144)==3 and ri(OTHER+0x150)==0
 call('update');call('update',OTHER);assert ri(ACT+0x13c)==ri(OTHER+0x13c)==0
print('PASS',count,'schedule cases; both conversation owners; mask timing; one native bomb; shared launch and closure. Cycle index99 clears in native persistence table.')

# Golf reveal must occur after Klaas begins his egg line, then disappear on close.
for own in [0,1]:
 for actor,role in [(ACT,own),(OTHER,own^1)]:
  wr(actor,bytes(0x160));wr(actor,pack('>H',0x2b));wr(actor+0x1c,pack('>H',16+role));call('init',actor)
 wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER);wi(SAVE+0x18,2);wr(SAVE+0xc,pack('>H',0xe000));wr(SAVE+0xf5b,b'\x00');wr(SAVE+0x3f42,b'\x02')
 state['accepted']=1;call('update');state['accepted']=0
 wi(ACT+0x148,4);call('update');assert ri(ACT+0x154)==ri(OTHER+0x154)==0
 wi(ACT+0x148,9)
 for i in range(12):call('update');call('update',OTHER)
 assert ri(ACT+0x154)==own and ri(OTHER+0x154)==(own^1)and ri(ACT+0x14c)==12
 state['done']=1;call('update');state['done']=0
 assert ri(ACT+0x154)==ri(OTHER+0x154)==0 and ri(OTHER+0x150)==0
print('PASS: golf reveal timing and closure for both conversation owners; both day-two branches stay exclusive.')

# Check the actual script pointer passed by compiled C, not just its selected stage.
for region,first_index,day,night,launched in [(5,16,2,False,0x20),(6,21,2,True,0x20),(7,28,2,False,0),(8,32,2,True,0),(9,35,3,False,0x20),(10,43,3,True,0x20),(11,49,3,False,0),(12,52,3,False,0),(13,62,3,True,0)]:
 for own in [0,1]:
  for actor,role in [(ACT,own),(OTHER,own^1)]:
   wr(actor,bytes(0x160));wr(actor,pack('>H',0x2b));wr(actor+0x1c,pack('>H',region*2+role));call('init',actor)
  wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER);wi(SAVE+0x18,day);wr(SAVE+0xc,pack('>H',0xe000 if night else 0xa000 if region==12 else 0x6000));wr(SAVE+0xf5b,bytes([launched]));wr(SAVE+0x3f42,b'\x02')
  state['accepted']=1;call('update');state['accepted']=0;calls.clear();call('update')
  args=next(args for pc,args in calls if pc==0x8010bd58);script=rd(args[2],4)
  assert script[1]==0x0e and unpack('>H',script[2:4])[0]==m['ids'][first_index],(region,own,script.hex())
print('PASS: compiled C selects the intended first message in all four new encounters, for either speaker.')

# The courtyard's fixed camera is replaced for the conversation and restored afterwards.
CAM=0x80680000
wi(PLAY+0x800,CAM);wr(CAM+0x142,pack('>H',17));wr(CAM+0x148,pack('>H',7))
for actor,role in [(ACT,0),(OTHER,1)]:
 wr(actor,bytes(0x168));wr(actor,pack('>H',0x2b));wr(actor+0x1c,pack('>H',14+role));call('init',actor)
wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER);wi(SAVE+0x18,2);wr(SAVE+0xc,pack('>H',0x6000));wr(SAVE+0xf5b,b'\x00');wr(SAVE+0x3f42,b'\x02')
state['accepted']=1;call('update');state['accepted']=0
assert unpack('>H',rd(CAM+0x142,2))[0]==1
assert unpack('>H',rd(ACT+0x160,2))[0]==17
state['done']=1;call('update');state['done']=0
assert unpack('>H',rd(CAM+0x142,2))[0]==17 and unpack('>H',rd(CAM+0x148,2))[0]==7
print('PASS: courtyard conversation camera uses native NORMAL0 and restores the original setting and camera index.')
# Scheduled inn entrances must ask the existing native door to open on both sides.
DOOR=0x806A0000
wi(PLAY+0x1d44,DOOR);wr(DOOR,bytes(0x200));wr(DOOR,pack('>H',5));wr(DOOR+0x1c,pack('>H',0x28b))
for region,time in [(4,32676),(2,32756)]:
 for role in [0,1]:
  wr(ACT,bytes(0x168));wr(ACT+0x1c,pack('>H',region*2+role));call('init')
  wi(SAVE+0x18,1);wr(SAVE+0xc,pack('>H',time));wr(SAVE+0xf5b,b'\x00');wr(SAVE+0x3f42,b'\x02');wr(DOOR+0x1a7,b'\x00')
  call('update');assert rd(DOOR+0x1a7,1)!=b'\x00',(region,role)
print('PASS: both characters open the native inn door during their approach and lobby entry.')

# Observatory third speaker uses the actual native astronomer, for either owner.
ASTRO=0x806B0000
for own in [0,1]:
 for actor,role in [(ACT,own),(OTHER,own^1)]:
  wr(actor,bytes(0x168));wr(actor,pack('>H',0x2b));wr(actor+0x1c,pack('>H',24+role));call('init',actor)
 wr(ASTRO,bytes(0x168));wr(ASTRO,pack('>H',0x124));wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER);wi(OTHER+0x12c,ASTRO)
 call('astro_cb');assert ri(ACT+0x124)==ASTRO
 # The next update restores the partner before a normal child-speaker command.
 wi(SAVE+0x18,3);wr(SAVE+0xc,pack('>H',0xa000));wr(SAVE+0xf5b,b'\x00');wr(SAVE+0x3f42,b'\x02');call('update')
 assert ri(ACT+0x124)==OTHER
print('PASS: existing native astronomer focus callback and partner restoration for either conversation owner.')
# Both continuous routes enter the tunnel before switching to the observatory.
for own in [0,1]:
 wr(ACT,bytes(0x168));wr(ACT+0x1c,pack('>H',22+own));call('init');wi(SAVE+0x18,3);wr(SAVE+0xf5b,b'\x00');wr(SAVE+0x3f42,b'\x02');wi(PLAY+0x1ce4,0)
 positions=[]
 for t in range(38229,39845+(23 if own else 0),8):
  wr(SAVE+0xc,pack('>H',t));call('update');positions.append(unpack('>3f',rd(ACT+0x24,12)))
 assert max(sum((x-y)**2 for x,y in zip(a,b))**.5 for a,b in zip(positions,positions[1:]))<25
 assert positions[-1][0]>1780 and positions[-1][1]<85
print('PASS: both compiled routes stay continuous, descend through the tunnel and reach its far end before vanishing.')

# Full interior route follows collision floor, including the circular staircase.
from helpers import polygon_floor
floor=polygon_floor(r.read(1319))
for own in [0,1]:
 wr(ACT,bytes(0x168));wr(ACT+0x1c,pack('>H',24+own));call('init');wi(SAVE+0x18,3);wr(SAVE+0xf5b,b'\x00');wr(SAVE+0x3f42,b'\x02');wi(PLAY+0x1ce4,0)
 positions=[]
 for t in range(ASTRO_BOUND[own],41490,8):
  wr(SAVE+0xc,pack('>H',t));call('update');positions.append(unpack('>3f',rd(ACT+0x24,12)))
 assert positions[0][1]<-470 and positions[-1][1]>-90
 assert max(min(abs(floor(p[0]+dx,p[1],p[2]+dz)-p[1])for dx,dz in[(0,0),(3,0),(-3,0),(0,3),(0,-3)])for p in positions)<18
 assert max(sum((x-y)**2 for x,y in zip(a,b))**.5 for a,b in zip(positions,positions[1:]))<25
print('PASS: both interior routes ascend from the basement to the astronomer; sampled floor errors remain below one step.')
# No observatory conversation from the access corridor or while climbing stairs.
wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER)
for region in[12,14]:
 for own in[0,1]:
  for actor,role in[(ACT,own),(OTHER,own^1)]:
   wr(actor,bytes(0x168));wr(actor,pack('>H',0x2b));wr(actor+0x1c,pack('>H',region*2+role));call('init',actor)
  wi(ACT+0x12c,OTHER);wi(PLAY+0x1ce4,ACT);wi(SAVE+0x18,3);wr(SAVE+0x3f42,b'\x02');wr(SAVE+0xf5b,b'\x00')
  for t in[39900,40090,41000,41414,41415,41437,41438,42000]:
   calls.clear();wr(SAVE+0xc,pack('>H',t));call('update')
   offered=any(pc==0x800b8364 for pc,args in calls)
   assert offered==(region==12 and t>=(41438 if own else 41415)),(region,own,t,offered)
print('PASS: no tunnel or staircase conversation; each actor offers the astronomer dialogue only after reaching the upper floor.')

# A guard who has not accepted the code steps aside temporarily without granting it.
GUARD=0x806d0000
for actor,role in[(ACT,0),(OTHER,1)]:
 wr(actor,bytes(0x168));wr(actor,pack('>H',0x2b));wr(actor+0x1c,pack('>H',22+role));call('init',actor)
wr(GUARD,bytes(0x300));wr(GUARD,pack('>H',0x281));wi(GUARD+0x138,0x806c0000+0x94c)
wr(GUARD+8,pack('>3f',1388,200,-1795));wr(GUARD+0x24,pack('>3f',1388,200,-1795));wr(GUARD+0x16,pack('>h',-16384));wr(GUARD+0x2ae,pack('>h',4))
wi(PLAY+0x1ce4,ACT);wi(ACT+0x12c,OTHER);wi(OTHER+0x12c,GUARD);wi(SAVE+0x18,3);wr(SAVE+0x3f42,b'\x02');wr(SAVE+0xf5b,b'\x1b');wr(SAVE+0xf41,b'\x01')
for t in[39300,39325,39400,39590,39631]:
 wr(SAVE+0xc,pack('>H',t));call('update')
 assert rd(SAVE+0xf41,1)==b'\x01' and rd(SAVE+0xf5b,1)==b'\x1b'
 if t==39400:assert unpack('>3f',rd(GUARD+0x24,12))==(1387,200,-1845)and rd(GUARD+0x2ac,1)==b'\x01'
assert rd(GUARD+0x24,12)==pack('>3f',1388,200,-1795)and rd(GUARD+0x2ac,1)==b'\x00'
wr(GUARD+0x2ac,b'\x01');wr(GUARD+0x24,pack('>3f',1386,200,-1844));wr(SAVE+0xc,pack('>H',39400));call('update')
assert rd(GUARD+0x24,12)==pack('>3f',1386,200,-1844)
print('PASS: guard makes room for both walkers, returns afterwards, preserves code/quest flags, and leaves an already-open passage untouched.')
