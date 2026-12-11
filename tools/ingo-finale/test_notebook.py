import sys,json
from pathlib import Path
from struct import pack,unpack
sys.path[:0]=['/tmp/ingo-deps','/tmp/jabu-video-download/tools/brundle-labor']
from unicorn import *
from unicorn.mips_const import *
from build_native import Builder
b=Builder(Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/flamingo-running/finale/final.z64').read_bytes())
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);u.mem_map(0,0x1000000)
def wr(a,s):u.mem_write(a&0x7fffffff,bytes(s))
def rd(a,n):return bytes(u.mem_read(a&0x7fffffff,n))
def wi(a,n):wr(a,pack('>I',n&0xffffffff))
def ri(a):return unpack('>I',rd(a,4))[0]
BASE=0x800a5fe0;SAVE=0x801e6ef0;PLAY=0x80400000;BOOK=0x80600000;INPUT=0x80500000;RET=0x807f0000;STACK=0x807e0000
wr(BASE,b.code);calls=[]
def hook(cpu,pc,n,_):
 if pc==RET:cpu.emu_stop();return
 if pc in [0x80151e7c,0x8019ff78,0x80147cc4,0x801706a4]:
  args=[cpu.reg_read(r)for r in [UC_MIPS_REG_A0,UC_MIPS_REG_A1]];calls.append((hex(pc),args));cpu.reg_write(UC_MIPS_REG_V0,0);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
u.hook_add(UC_HOOK_CODE,hook);u.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
def call(pc,*args):
 for r,v in zip([UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2],args):u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,RET);u.emu_start(pc,RET,count=100000)
 assert u.reg_read(UC_MIPS_REG_PC)==RET,hex(u.reg_read(UC_MIPS_REG_PC))
wi(SAVE+0xbc,0x40000)
call(0x801520f8,PLAY,55);assert rd(PLAY+0x169bd,1)==b'\1';assert rd(PLAY+0x169be,1)==b'7'
call(0x801521e0,PLAY);assert rd(SAVE+0xf5b,1)==b'\x80';assert u.reg_read(UC_MIPS_REG_V0)==1
assert any(pc=='0x80151e7c'and arg[1]==12149 for pc,arg in calls),calls
assert any(pc=='0x8019ff78'and arg[0]==0x4855 for pc,arg in calls)
call(0x801520f8,PLAY,55);assert rd(PLAY+0x169bd,1)==b'\0' # No duplicate notice.
wr(BOOK,b'\2');wi(BOOK+0x40,0x80610000);wi(BOOK+0x88,0x80620000);wi(BOOK+0x94,3);wi(BOOK+0x9c,18)
calls.clear();call(0x80170760,PLAY,BOOK,INPUT)
assert any(pc=='0x80151e7c'and args[1]==12148 for pc,args in calls),calls
assert ri(BOOK+0x94)+ri(BOOK+0x9c)==21
# Down cannot leave the final person row, up scrolls back normally.
wr(INPUT+0x15,bytes([(-80)&255]));call(0x80170760,PLAY,BOOK,INPUT);assert ri(BOOK+0xa4)==0
wr(INPUT+0x15,b'\x50');call(0x80170760,PLAY,BOOK,INPUT);assert ri(BOOK+0x94)==2
proof={'nativeNotification':True,'nativeWriteSound':True,'savedPersonFlag':True,'noDuplicateNotification':True,'actualPerson22Description':True,'lastRowBounded':True,'scrollBackWorks':True,'cyclePersistenceMask':hex(unpack('>H',bytes(b.code[0x121c76:0x121c78]))[0])}
print(json.dumps(proof,indent=2));Path('/tmp/flamingo-running/notebook-test.json').write_text(json.dumps(proof,indent=2))
