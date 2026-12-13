"""Run the shipped MIPS voice hooks, including native carriage-flag detection."""
from pathlib import Path
from struct import pack,unpack_from as u
import sys,json
T=Path(__file__).resolve().parents[1];sys.path[:0]=['/tmp/ingo-deps',str(T/'brundle-labor')]
from unicorn import *
from unicorn.mips_const import *
from build_native import Builder
out=Path(sys.argv[1]);b=Builder((out/'final.z64').read_bytes());m=json.load(open(out/'build.json'));raw=b.r.read(m['slot']);uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x800000);uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
D=0x80400000;A=0x80500000;RET=0x80680000;STACK=0x80690000;wr=lambda a,s:uc.mem_write(a&0x7fffff,bytes(s));rd=lambda a,n:bytes(uc.mem_read(a&0x7fffff,n));wr(D,raw);calls=[]
def hook(cpu,pc,n,user):
 if pc==RET:cpu.emu_stop()
 elif pc in(0x801a6bbc,0x800b8c4c,0x801a073c):
  pitch=None
  if pc==0x801a6bbc:pitch=u('>f',rd(cpu.reg_read(UC_MIPS_REG_A3),4))[0]
  calls.append((pc,cpu.reg_read(UC_MIPS_REG_A0),pitch));cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook);cases=[]
for cart in(0,0x20):
 for random in(0,1):
  for id in(0x6854,0x6855,0x6856,0x6857,0x687c,0x687d,0x687e,0x1800):
   wr(A,bytes(0xb80));wr(A+0x4ac,pack('>I',cart));calls.clear()
   for reg,val in[(UC_MIPS_REG_A0,A+0xec if random else A),(UC_MIPS_REG_A1,id),(UC_MIPS_REG_A2,2),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,val)
   start=D+m['wrappers']+(120 if random else 80);uc.emu_start(start,RET,count=100000);assert uc.reg_read(UC_MIPS_REG_PC)==RET
   if id==0x1800:assert len(calls)==1 and calls[0][0]==(0x801a073c if random else 0x800b8c4c)
   elif cart:assert len(calls)==1 and calls[0][0]==0x801a6bbc and calls[0][1]==id and abs(calls[0][2]-.6)<1e-6
   else:assert not calls
   cases.append({'bandit':bool(cart),'random':bool(random),'id':id,'audible':bool(calls)})
(out/'voice-tests.json').write_text(json.dumps({'nativeMipsCases':cases,'count':len(cases),'banditPitch':.6,'nonVoiceCallsPreserved':True},indent=2));print('PASS',len(cases),'shipped MIPS voice cases')
