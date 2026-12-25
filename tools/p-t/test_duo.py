"""Run the compiled actor from the patched ROM against mock talk callbacks."""
import sys,json
from pathlib import Path
from struct import *
T=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(T/'joko-klaas'))
import romio
from unicorn import *
from unicorn.mips_const import *
romio.DMA_OFFSET=0x1a8d0
r=romio.Rom(Path(sys.argv[1]).read_bytes())
start,end=unpack_from('>2I',r.read(49),0x109b20+0x5a*32)
bank=r.read(41)
d=bank[start-r.entries[41][0]:end-r.entries[41][0]]
info=unpack_from('>H',d,18)[0]+16
messages={}
index=r.read(46)
for at in range(0,len(index)-8,8):
 tid,kind,s,e=unpack_from('>HHI4xI',index,at)
 messages[tid]=bank[s&0xffffff:e&0xffffff]
for key in ('Fp','Fg'):
 tid=json.loads((T/'doctor/metadata.json').read_text())['messages']['ids'][key][0]
 assert b'Wie eigenartig.' in messages[tid]
assert len([i for i in messages.values()if b'Wie eigenartig.' in i])>=2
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
def call(offset,actor):
 for reg,value in [(UC_MIPS_REG_A0,actor),(UC_MIPS_REG_A1,PLAY),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RETURN)]:
  uc.reg_write(reg,value)
 uc.emu_start(JA+offset,RETURN,count=2000)
 assert uc.reg_read(UC_MIPS_REG_PC)==RETURN
 assert uc.reg_read(UC_MIPS_REG_SP)==STACK

def dialogue(script,role,no):
 lines=[]
 while True:
  op=rd(script,1)[0]
  if op==0x12:
   assert rd(script+1,1)==b'\x10'
   return lines
  if op==5:
   script+=7+unpack('>h',rd(script+1+2*no,2))[0]
   continue
  who,cmd,tid,wait=unpack('>BBHB',rd(script,5))
  assert cmd==14 and wait==12 and who in (23,24)
  msg=messages[tid]
  assert msg[12]==ord('PT'[role^(who==23)])
  lines.append(tid)
  script+=5

wi(PLAY+0x1ce4,ACT)
wi(ACT+0x12c,OTHER)
wr(SAVE+0x3f42,b'\x02')
for role,a in enumerate((ACT,OTHER)):
 wr(a,pack('>H',0x5a))
 wr(a+28,pack('>H',role))
 call(0,a)
for day in [1,2,3]:
 wi(SAVE+24,day)
 for form in (4,2):
  wr(SAVE+32,bytes([form]))
  for repeat in (0,1):
   for role,a in enumerate((ACT,OTHER)):
    state.update(accepted=1,done=0)
    call(80,a)
    assert ri(a+324)==1
    call(80,OTHER if role==0 else ACT)
    assert ri(OTHER+324 if role==0 else ACT+324)==0
    script=JA+info+ri(a+340)
    yes,no=[dialogue(script,role,i) for i in (0,1)]
    assert len(no)>len(yes)
    assert b'Viertelstunde' in messages[no[-1]]
    assert b'gestern' in messages[yes[-1]]
    assert (b'\xc2' in messages[yes[0]])==bool(repeat)
    if not repeat:assert yes[0]==[0x3000,0x300d,0x3019][day-1]
    prior=ri(a+332)
    state.update(accepted=0,done=1)
    call(80,a)
    assert not ri(a+324) and ri(ACT+332)==ri(OTHER+332)
    if role==0:wi(ACT+332,prior);wi(OTHER+332,prior)
assert ri(ACT+332)==63
print('OK: 3 days, 2 forms, 2 speakers, 2 visits, both branches and Doctor texts')
