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
 if pc in [0x800b8254,0x80123894,0x800b8364,0x8010bd58,0x800ba9e4]:
  args=[cpu.reg_read(reg)for reg in[UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3]];calls.append((pc,args))
  result=state.get('accepted',0)if pc==0x800b8254 else state.get('done',0)if pc==0x8010bd58 else 0
  cpu.reg_write(UC_MIPS_REG_V0,result);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
def call(name,actor=ACT):
 for reg,value in[(UC_MIPS_REG_A0,actor),(UC_MIPS_REG_A1,PLAY),(UC_MIPS_REG_A2,JA+m['info']),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RETURN)]:uc.reg_write(reg,value)
 uc.emu_start(JA+160+m['symbols'][name],RETURN,count=3000)
 assert uc.reg_read(UC_MIPS_REG_PC)==RETURN
 assert uc.reg_read(UC_MIPS_REG_SP)==STACK
count=0
for loc in range(5):
 for role in range(2):
  for day in[1,2,3]:
   for time in[0,0x3fff,0x4000,28672,31187,31188,31217,31218,31402,31403,31447,31448,32084,32085,32130,32131,32721,32722,32744,32745,0x7fff,0x8000,0xbfff,0xc000,0xffff]:
    for launched in[0,0x20]:
     for lang in[0,2]:
      wr(ACT,bytes(0x160));wr(ACT+0x1c,pack('>H',loc*2+role));wr(SAVE+0x18,pack('>I',day));wr(SAVE+0xc,pack('>H',time));wr(SAVE+0xf5b,bytes([launched]));wr(SAVE+0x3f42,bytes([lang]));call('init');call('update')
      visible=day==1 and lang==2 and [not launched and 0x4000<=time<(31218 if role else 31188),bool(launched),not launched and (32745 if role else 32722)<=time<0xc000,not launched and(time<0x4000 or time>=0xc000),not launched and 0x4000<=time<(32745 if role else 32722)][loc]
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
