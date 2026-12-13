"""Exercise the compiled MIPS encounter gate and dialogue completion flag."""
from pathlib import Path
from struct import pack,unpack_from as u
import sys,json
T=Path(__file__).resolve().parents[1];sys.path[:0]=['/tmp/ingo-deps',str(T/'brundle-labor')]
from unicorn import *
from unicorn.mips_const import *
from build_native import Builder
out=Path(sys.argv[1]);b=Builder((out/'final.z64').read_bytes());meta=json.loads((out/'build.json').read_text());v,end=u('>2I',b.code,0x109b20+0x4b*32);entry=b.r.entries[8];raw=b.r.read(8)[v-entry[0]:end-entry[0]]
uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x800000);uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
D=0x80400000;A=0x80500000;P=0x80502000;RET=0x80680000;STACK=0x80690000;SAVE=0x801e6ef0
wr=lambda a,s:uc.mem_write(a&0x7fffff,bytes(s));wi=lambda a,n:wr(a,pack('>I',n));rd=lambda a:bytes(uc.mem_read(a&0x7fffff,1))[0];wr(D,raw);killed=[];complete=False
stubs={0x800b670c,0x800b3b14,0x800e1134,0x8010bd58,0x800b763c,0x800e7bb8,0x800e26e8}
def hook(cpu,pc,n,user):
 if pc==RET:cpu.emu_stop()
 elif pc in stubs:
  if pc==0x800b670c:killed.append(True)
  cpu.reg_write(UC_MIPS_REG_V0,1 if pc==0x8010bd58 and complete else 0);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
def call(offset):
 for reg,val in[(UC_MIPS_REG_A0,A),(UC_MIPS_REG_A1,P),(UC_MIPS_REG_A2,D+meta['info']),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,val)
 uc.emu_start(D+offset,RET,count=100000);assert uc.reg_read(UC_MIPS_REG_PC)==RET
cases=[]
for which,flag in[(0,0),(1,0),(0,0x40),(1,0x40)]:
 wr(A,bytes(0x5e0));wr(A+0x1c,pack('>H',which));wr(SAVE+0xf5b,bytes([flag|0x30]));killed.clear();call(0);assert bool(killed)==(bool(which)!=bool(flag&0x40));assert rd(SAVE+0xf5b)==flag|0x30;cases.append({'encounter':which,'alreadyMet':bool(flag),'spawned':not killed})
wr(A,bytes(0x5e0));wr(SAVE+0xf5b,b'\x30');wr(A+0x1c,b'\x00\x00');wi(A+0x1a4,1);wi(A+0x1ac,0);complete=True;call(80);assert rd(SAVE+0xf5b)==0x70
meta={'nativeMipsGateCases':cases,'completedWellDialogueUnlocksTower':True,'existingFlagsPreserved':True};(out/'progress-tests.json').write_text(json.dumps(meta,indent=2));print('PASS: native gates, dialogue completion and existing flags.')
