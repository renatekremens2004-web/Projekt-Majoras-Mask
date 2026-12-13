"""Run the shipped MIPS wrapper; detect misaligned writes and day leakage."""
from pathlib import Path
from struct import pack,unpack_from as u
import sys,json
sys.path[:0]=['/tmp/ingo-deps',str(Path(__file__).resolve().parents[1]/'brundle-labor')]
from unicorn import *
from unicorn.mips_const import *
from build_native import Builder
out=Path(sys.argv[1]);b=Builder((out/'final.z64').read_bytes());meta=json.loads((out/'build.json').read_text());raw=b.r.read(meta['slot']);old=Builder(Path('/tmp/pikmin/carry-build/final.z64').read_bytes()).r.read(meta['slot']);uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x800000);uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
D=0x80400000;A=0x80500000;P=0x80502000;RET=0x80680000;STACK=0x80690000;SAVE=0x801e6ef0
wr=lambda a,s:uc.mem_write(a&0x7fffff,bytes(s));wi=lambda a,n:wr(a,pack('>I',n));wr(D,raw);wi(A+0x58,0x3c23d70a)
info=meta['info'];nativeUpdate=u('>I',raw,info+4)[0];calls=[]
def hook(cpu,pc,n,user):
 if pc==RET:cpu.emu_stop()
 elif pc==D+nativeUpdate:calls.append(pc);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook);s=meta['script'];tests=[]
for day,scene,schedule,lang in[(2,0x15,2,2),(1,0x15,2,2),(3,0x15,2,2),(2,0x15,1,2),(2,0x27,2,2),(2,0x15,2,0),(2,0x15,2,2)]:
 wi(SAVE+0x18,day);wr(P+0xa4,pack('>H',scene));wr(SAVE+0x3f42,bytes([lang]));wr(A+0x1d8,bytes([schedule]));
 for reg,v in[(UC_MIPS_REG_A0,A),(UC_MIPS_REG_A1,P),(UC_MIPS_REG_A2,D+info),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,v)
 uc.emu_start(D+meta['helper']+meta['symbols']['update'],RET,count=100000);assert uc.reg_read(UC_MIPS_REG_PC)==RET
 expected=bytearray(old[s:s+108]);on=(day,scene,schedule,lang)==(2,0x15,2,2)
 if on:
  for at,value in[(1,meta['messages'][0]),(0x15,meta['messages'][1]),(0x20,10),(0x28,100),(0x3e,(-100)&65535),(0x4d,(-10)&65535)]:expected[at:at+2]=pack('>H',value)
 actual=bytes(uc.mem_read((D+s)&0x7fffff,108));assert actual==expected,(day,scene,schedule,lang,actual.hex(),expected.hex());tests.append({'day':day,'scene':scene,'schedule':schedule,'language':lang,'discount':on})
assert len(calls)==len(tests);(out/'discount-tests.json').write_text(json.dumps({'nativeMipsCases':tests,'alignmentFaults':0,'scriptOpcodesPreserved':True,'nativeUpdatePreserved':True},indent=2));print('PASS: 7 shipped MIPS cases; intact opcodes, aligned stores, day/language restoration.')
