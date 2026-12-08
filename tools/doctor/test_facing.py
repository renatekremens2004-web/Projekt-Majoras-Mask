"""Run the shipped Joko/Klaas update with players at different bearings."""
import sys,json
from pathlib import Path
from struct import pack,unpack_from
sys.path.insert(0,'/tmp/mm-tools')
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import *
from build import Builder

root=Path(sys.argv[1]);report=json.loads((root/'metadata.json').read_text())
raw=bytearray(Builder((root/'test.z64').read_bytes()).r.read(1568))
D=0x80400000;A=0x80500000;B=0x80500400;P=0x80502000;S=0x801e6ef0
RET=0x80590000;STACK=0x805a0000
site=report['jokoFacing']['site'];tramp=report['jokoFacing']['trampoline']
footer=len(raw)-unpack_from('>I',raw,len(raw)-4)[0]
count=unpack_from('>I',raw,footer+16)[0]
assert 0x44000000|site in unpack_from('>'+str(count)+'I',raw,footer+20)
raw[site:site+4]=pack('>I',0x0c000000|(((D+tramp)>>2)&0x3ffffff))
uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x1000000)
uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
def wr(a,b):uc.mem_write(a&0x7fffffff,bytes(b))
def wi(a,n):wr(a,pack('>I',n&0xffffffff))
def wh(a,n):wr(a,pack('>H',n&65535))
def rh(a):return unpack_from('>h',bytes(uc.mem_read(a&0x7fffffff,2)))[0]
wr(D,raw)
def hook(cpu,pc,n,arg):
 if pc==RET:cpu.emu_stop()
 elif pc in [0x800b8254,0x80123894,0x800b8364,0x8010bd58]:
  cpu.reg_write(UC_MIPS_REG_V0,0);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
count=0
for region in [0,5,7,12,13]:
 for role in [0,1]:
  for player in [-24000,0,24000]:
   for q,r in [(A,role),(B,role^1)]:
    wr(q,bytes(0x168));wh(q,0x2b);wh(q+0x1c,region*2+r)
    wh(q+0xbe,21100 if r else 16000);wh(q+0x92,player);wh(q+0x160,-1)
   wi(P+0x1ce4,A);wi(A+0x12c,B);wi(B+0x12c,0)
   wi(A+0x144,1);wi(B+0x150,A)
   wi(S+0x18,3);wh(S+0xc,0xb000);wr(S+0x3f42,b'\x02')
   for actor in [A,B]:
    before=rh(actor+0xbe)
    for reg,value in [(UC_MIPS_REG_A0,actor),(UC_MIPS_REG_A1,P),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,value)
    uc.emu_start(D+80,RET,count=10000)
    assert uc.reg_read(UC_MIPS_REG_PC)==RET
    assert uc.reg_read(UC_MIPS_REG_SP)==STACK
    difference=((player-before+32768)&65535)-32768
    expected=before if region==12 else ((before+max(-1536,min(1536,difference))+32768)&65535)-32768
    assert rh(actor+0xbe)==expected,(region,role,player,rh(actor+0xbe),expected)
    count+=1
print('PASS',count,'shipped MIPS update cases: both roles retain astronomer-facing yaw in region 12; other conversations still turn to the player. Stack and relocation checked.')
