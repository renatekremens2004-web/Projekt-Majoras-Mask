import sys,json
from pathlib import Path
from struct import *
sys.path[:0]=['/tmp/mm-tools','/workspace/Fortschritt-DEBUG']
import romio
from unicorn import *
from unicorn.mips_const import *
romio.DMA_OFFSET=0x1a8d0
r=romio.Rom(Path('/tmp/bernd/test.z64').read_bytes());c=r.read(49)
row=unpack_from('>8I',c,0x109b20+0x29*32);d=r.read(1567);profile=row[5]-row[2];init,_,update,draw=unpack_from('>4I',d,profile+16)
JA=0x80400000;ACT=0x80500000;PLAY=0x80501000;SAVE=0x801e6ef0;RETURN=0x80550000;STACK=0x80560000
uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x1000000)
def wr(at,d):uc.mem_write(at&0x7fffffff,bytes(d))
def rd(at,n):return bytes(uc.mem_read(at&0x7fffffff,n))
wr(JA,d);wr(SAVE+0x3f42,b"\x02");state={};calls=[]
def hook(cpu,pc,n,arg):
 if pc==RETURN:cpu.emu_stop();return
 if pc in[0x800b5b20,0x800b8254,0x80123894,0x800b8364,0x80151df4]:
  args=[cpu.reg_read(reg)for reg in[UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2]];calls.append((pc,args))
  result=state['rock']if pc==0x800b5b20 else state['accepted']if pc==0x800b8254 else 0
  cpu.reg_write(UC_MIPS_REG_V0,result);cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
count=0
for mode in range(6):
 for day in[1,2,3]:
  for minute in[0,359,360,1079,1080,1439]:
   for rock in[0,1]:
    for accepted in[0,1]:
     state.update(rock=rock,accepted=accepted);calls.clear();wr(ACT,bytes(0x148));wr(ACT+0x1c,pack('>H',mode));wr(SAVE+0x18,pack('>I',day));wr(SAVE+0xc,pack('>H',minute*65536//1440))
     for reg,value in[(UC_MIPS_REG_A0,ACT),(UC_MIPS_REG_A1,PLAY),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RETURN)]:uc.reg_write(reg,value)
     uc.emu_start(JA+update-row[2],RETURN,count=1000)
     visible=day==mode//2+1 and ((360<=minute<1080)==(mode%2==0))
     actual=unpack('>I',rd(ACT+0x13c,4))[0]
     assert bool(actual)==visible,(mode,day,minute,hex(actual))
     assert uc.reg_read(UC_MIPS_REG_SP)==STACK
     if visible:
      expected=0x2a80+[0,2 if rock else 1,3,4,5,6][mode]
      if accepted:assert calls[-1]==(0x80151df4,[PLAY,expected,ACT]),calls
      else:assert unpack('>H',rd(ACT+0x116,2))[0]==expected
     count+=1
print('PASS',count,'schedule/dialog/rock/acceptance cases; stack restored.')
Path('/tmp/bernd/schedule-test.txt').write_text(f'PASS {count} schedule/dialog cases; stack restored. Native room loading tested separately in emulator.\n')
