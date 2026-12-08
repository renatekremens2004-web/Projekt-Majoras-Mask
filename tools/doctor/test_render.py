"""Execute shipped draw code and verify setup precedes custom display lists."""
import sys,json
from pathlib import Path
from struct import pack,unpack_from
sys.path.insert(0,'/tmp/mm-tools')
from unicorn import *
from unicorn.mips_const import *
from build import Builder
root=Path(sys.argv[1]);r=Builder((root/'test.z64').read_bytes()).r;m=json.loads((root/'metadata.json').read_text())
for slot,name in [(1569,'actor'),(1570,'tardis')]:
 uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x1000000)
 uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
 D=0x80400000;A=0x80500000;P=0x80502000;G=0x80600000;HEAD=0x80610000;RET=0x80590000;STACK=0x805a0000
 def wr(a,b):uc.mem_write(a&0x7fffffff,bytes(b))
 def wi(a,n):wr(a,pack('>I',n&0xffffffff))
 def ri(a):return unpack_from('>I',bytes(uc.mem_read(a&0x7fffffff,4)))[0]
 wr(D,r.read(slot));wi(P,G);wi(G+0x2b0,HEAD)
 wi(0x801e6ef0+0x18,1);wr(0x801e6ef0+0xc,pack('>H',0x5555));wr(0x801e6ef0+0x3f42,b'\x02');wr(P+0xa4,pack('>H',45))
 calls=[]
 def hook(cpu,pc,n,arg):
  if pc==RET:cpu.emu_stop();return
  if pc in [0x8012c73c,0x800bdd44]:
   calls.append(pc);head=ri(G+0x2b0)
   if pc==0x8012c73c:
    assert cpu.reg_read(UC_MIPS_REG_A0)==G;wi(head,0xde000000);wi(head+4,0x801c2060)
   else:
    assert calls==[0x8012c73c,0x800bdd44]
    wi(head,0xde000000);wi(head+4,cpu.reg_read(UC_MIPS_REG_A1))
   wi(G+0x2b0,head+8);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
 uc.hook_add(UC_HOOK_CODE,hook)
 for reg,value in [(UC_MIPS_REG_A0,A),(UC_MIPS_REG_A1,P),(UC_MIPS_REG_A2,D+m[name]['info']),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,value)
 uc.emu_start(D+160+m[name]['symbols']['draw'],RET,count=100000)
 assert uc.reg_read(UC_MIPS_REG_PC)==RET and uc.reg_read(UC_MIPS_REG_SP)==STACK
 assert calls==[0x8012c73c,0x800bdd44]
 assert (ri(HEAD),ri(HEAD+4))==(0xde000000,0x801c2060)
 print('PASS',name,'shipped draw initializes opaque graphics state before mesh commands and preserves the setup command and stack.')
