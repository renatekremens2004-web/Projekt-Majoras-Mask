"""Exercise the compiled update wrapper for farm, race and carriage actors."""
from pathlib import Path
from struct import pack,unpack_from as u
import sys,json
T=Path(__file__).resolve().parents[1];sys.path[:0]=['/tmp/ingo-deps',str(T/'brundle-labor')]
from unicorn import *
from unicorn.mips_const import *
from build_native import Builder
out=Path(sys.argv[1]);b=Builder((out/'final.z64').read_bytes());m=json.load(open(out/'build.json'));raw=b.r.read(m['slot']);uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x800000);uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
D=0x80400000;A=0x80500000;RET=0x80680000;STACK=0x80690000;wr=lambda a,s:uc.mem_write(a&0x7fffff,bytes(s));rd=lambda a,n:bytes(uc.mem_read(a&0x7fffff,n));wr(D,raw);native=D+u('>I',raw,m['info']+4)[0]
def hook(cpu,pc,n,user):
 if pc==RET:cpu.emu_stop()
 elif pc==native:cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook);cases=[]
for cart in(0,0x20):
 for params in(1,2,3,4,0xfe04):
  wr(A,bytes(0xb80));wr(A+0x1c,pack('>H',params));wr(A+0x24,pack('>3f',10,20,30));wr(A+0x4ac,pack('>I',cart));wr(A+0x98,pack('>f',50));wr(A+0x92,pack('>h',1000));wr(A+0xbe,pack('>h',2000))
  for reg,val in[(UC_MIPS_REG_A0,A),(UC_MIPS_REG_A1,0x80700000),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,val)
  uc.emu_start(D+m['wrappers'],RET,count=100000);assert uc.reg_read(UC_MIPS_REG_PC)==RET
  typ=params&0x1ff;y=u('>f',rd(A+0x40,4))[0];yaw=u('>h',rd(A+0xbe,2))[0];expected=115 if cart else 125 if typ==2 else 82 if typ==4 else 0;assert y==expected,(params,cart,y,expected);assert yaw==(1000 if typ==4 and not cart else 2000)
  cases.append({'params':params,'bandit':bool(cart),'focusY':y,'turnsToPlayer':yaw==1000})
(out/'role-tests.json').write_text(json.dumps({'count':len(cases),'nativeUpdateIntercepted':True,'compiledWrapperCases':cases},indent=2));print('PASS',len(cases),'compiled role cases')
