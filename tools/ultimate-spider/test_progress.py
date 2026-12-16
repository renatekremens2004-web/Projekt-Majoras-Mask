"""Run compiled big-endian MIPS encounter, combat and permanent-save gates."""
from pathlib import Path
from struct import pack,unpack_from as u
import sys,json
T=Path(__file__).resolve().parents[1];sys.path[:0]=['/tmp/ingo-deps',str(T/'brundle-labor')]
from unicorn import *
from unicorn.mips_const import *
from build_native import Builder
out=Path(sys.argv[1]);b=Builder((out/'final.z64').read_bytes());meta=json.loads((out/'build.json').read_text());v,end=u('>2I',b.code,0x109b20+0x56*32);raw=b.r.read(8)[v-b.r.entries[8][0]:end-b.r.entries[8][0]];info=16+u('>h',raw,18)[0]
uc=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_BIG_ENDIAN);uc.mem_map(0,0x800000);uc.reg_write(UC_MIPS_REG_CP0_STATUS,0x20000000)
D=0x80400000;A=0x80500000;P=0x80510000;PL=0x80540000;RET=0x80680000;STACK=0x80690000;SAVE=0x801e6ef0
wr=lambda a,s:uc.mem_write(a&0x7fffff,bytes(s));wi=lambda a,n:wr(a,pack('>I',n));rd=lambda a:bytes(uc.mem_read(a&0x7fffff,1))[0];ri=lambda a:u('>I',uc.mem_read(a&0x7fffff,4))[0];wr(D,raw);wi(P+0x1ccc,PL);wf=lambda a,n:wr(a,pack('>f',n));calls={};heap=0x80580000;collected=False
sounds=[];effects=[];frees=[];age=0;stubs={0x800b09f4,0x800b6490,0x800b3b14,0x800e1134,0x800b763c,0x800e7bb8,0x800e26e8,0x800e2500,0x800e2318,0x800b8c4c,0x80102b60,0x80102a60,0x80080ce0,0x801a4e1c,0x801a9868,0x80190298,0x8018c354,0x80102ae0,0x800e0fac,0x800b5cdc,0x800b5d20,0x800b87a0}
def hook(cpu,pc,n,user):
 global heap,collected
 if pc==RET:cpu.emu_stop()
 elif pc in stubs:
  calls[pc]=calls.get(pc,0)+1
  if pc==0x800b8c4c:sounds.append((age,cpu.reg_read(UC_MIPS_REG_A1)))
  if pc==0x800b09f4:effects.append(cpu.reg_read(UC_MIPS_REG_A1))
  if pc==0x80102ae0:frees.append((age,cpu.reg_read(UC_MIPS_REG_A0)))
  if pc==0x800b5cdc:cpu.reg_write(UC_MIPS_REG_V0,int(collected))
  if pc==0x800b5d20:collected=True
  if pc==0x80102b60:
   for reg in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2):wi(cpu.reg_read(reg),0x80000)
  if pc==0x80102a60:cpu.reg_write(UC_MIPS_REG_V0,heap);heap+=cpu.reg_read(UC_MIPS_REG_A0)+64
  if pc==0x800b6490:wi(cpu.reg_read(UC_MIPS_REG_A0)+0x138,0)
  cpu.reg_write(UC_MIPS_REG_PC,cpu.reg_read(UC_MIPS_REG_RA))
uc.hook_add(UC_HOOK_CODE,hook)
def call(offset):
 for reg,val in[(UC_MIPS_REG_A0,A),(UC_MIPS_REG_A1,P),(UC_MIPS_REG_A2,D+info),(UC_MIPS_REG_SP,STACK),(UC_MIPS_REG_RA,RET)]:uc.reg_write(reg,val)
 uc.emu_start(D+offset,RET,count=1000000);assert uc.reg_read(UC_MIPS_REG_PC)==RET
samples=[]
for j in range(1200):
 wr(A,bytes(0x2000));wr(SAVE+0xf5b,b'\xa0');wi(P+0x18840,j*19);wr(SAVE+0xc,pack('>H',j*41%65536));wi(SAVE+0x18,j%3+1);call(0);assert rd(SAVE+0xf5b)&0xf0==0xa0;samples.append(ri(A+0x1a0)==8)
assert .05<sum(samples)/len(samples)<.12
# Eighth entry is a hard ceiling, regardless of RNG; latched appearance survives leaving.
for seed in range(50):
 wr(SAVE+0xf5b,b'\xb0')
 for entry in range(1,9):
  wr(A,bytes(0x2000));wi(P+0x18840,seed*29+entry*13);call(0)
  if ri(A+0x1a0)==8:break
 assert entry<=8 and rd(SAVE+0xf5b)==0xb7
 wr(A,bytes(0x2000));call(0);assert ri(A+0x1a0)==8 and ri(A+0x1b0)==48
# Fully initialised enemy removed, pending initialiser left untouched.
E=0x80550000;F=E+0x300;wi(P+0x1cf0,E);wi(E+0x12c,F);wi(E+0x138,0x80123456);wi(F+0x130,0x80123456);wi(F+0x138,0x80123456);wi(A+0x1a4,20);call(80);assert ri(E+0x138)==0 and ri(F+0x138)==0x80123456;wi(P+0x1cf0,0);assert ri(A+0x1a0)==1
# Proximity starts battle; departure is not a victory. Descending lasts eighteen native ticks.
wf(A+0x24,608);wf(A+0x28,170);wf(A+0x2c,1330);wf(PL+0x24,650);wf(PL+0x28,-90);wf(PL+0x2c,1800);call(80);assert ri(A+0x1a0)==2
for _ in range(18):call(80)
assert ri(A+0x1a0)==3 and not(rd(SAVE+0xf5b)&8)
# Compiled retreat: distance grows, damage is disabled, then the spider turns back.
wi(A+0x1a0,3);wi(A+0x208,18);wi(A+0x200,0);wf(A+0x24,668);wf(A+0x28,-85);wf(A+0x2c,1420);wf(PL+0x24,650);wf(PL+0x2c,1800);beforeAT=calls.get(0x800e2318,0);call(80);assert ri(A+0x1a0)==5
for _ in range(50):call(80)
assert ri(A+0x1a0)==5 and ri(A+0x1b8)==1 and calls.get(0x800e2318,0)==beforeAT
x=u('>f',uc.mem_read((A+0x24)&0x7fffff,4))[0];z=u('>f',uc.mem_read((A+0x2c)&0x7fffff,4))[0];assert (x-668)**2+(z-1420)**2>200**2
wf(PL+0x24,x+100);wf(PL+0x2c,z+300)
for _ in range(13):call(80)
assert ri(A+0x1a0)in(3,4) and ri(A+0x200)>0
wi(A+0x1a0,3);wi(A+0x1b0,48)
# Receive real collision flags, not a bespoke damage function: weapon hit -> HP -> death latch.
H=0x80560000;wi(H,0x20);wi(A+0x150+0x3c,H)
for _ in range(16):
 wi(A+0x1a0,3);wi(A+0x1b4,0);wr(A+0x150+0x11,b'\x0b');call(80)
assert ri(A+0x1a0)==6 and rd(SAVE+0xf5b)==0xbf
if 'victory' in meta:
 seq=0x800a5fe0+0x132ef0+99*16
 cue,claim=meta['jingleAt'],meta['claimAt']
 assert meta['firstFlameAt'] < cue < meta['lastModelExclusive'] < meta['freeAt'] < meta['rewardVisibleAfter'] < claim
 assert (claim-cue-3)*.06 >= meta['victory']['seconds']
 for age in range(1,claim+1):
  call(80)
  if age<64:assert not frees
  if age==64:assert len(frees)==len(set(frees))==5 and all(k==64 and v for k,v in frees)
  assert (ri(seq)==meta['victory']['sequencePhysical']) == (cue<=age<claim)
  if age<meta['firstFlameAt']:assert not effects
  if age==meta['firstFlameAt']:assert effects.count(32)==1
  if age<=meta['rewardVisibleAfter']-1:assert ri(A+0x1a0)==6
  if meta['rewardVisibleAfter']<=age<claim:assert ri(A+0x1a0)==9 and not calls.get(0x800b87a0)
 assert ri(seq)==0 and calls[0x800b87a0]==1
 assert [pair for pair in sounds if pair[0]>0]==[(14,0x3878)]
 assert not any(sound in (0x28d5,0x28a7,0x28e1) for _,sound in sounds)
 assert effects.count(32)==20 and effects.count(1)>=32
else:
 for _ in range(35):call(80)
assert ri(A+0x1a0)==9
wi(A+0x120,PL);call(80);assert collected
for _ in range(3):call(80)
assert ri(A+0x1a0)==7
wr(A,bytes(0x2000));call(0);call(80);assert ri(A+0x1a0)==7 and rd(SAVE+0xf5b)==0xbf
# Run the native two-bit-per-flag persistence rule for all input values.
mask=meta['newPersistenceMask'];old=meta['previousPersistenceMask']
for value in range(256):
 def rewind(m):return sum((value&(1<<bit)) if ((m>>(2*bit))&3)==3 else 0 for bit in range(8))
 assert rewind(mask)&15==value&15 and rewind(mask)&240==rewind(old)&240
report={'compiledMipsExecuted':True,'randomSamples':len(samples),'sampledSpawnFraction':sum(samples)/len(samples),'guaranteedByEighthEntry':True,'abandonmentLatchesAppearanceAndResetsHP':True,'pendingActorInitialisersPreserved':True,'nativeCollisionHitDeathGate':True,'defeatedGateOnReentry':True,'nativeHeartOfferAndCollectionGate':True,'compiledRetreatAndTurnBack':True,'noBiteColliderDuringRetreat':True,'heartClaimSurvivesCycleReset':bool(u('>I',b.code,meta['scenePersistenceMaskOffset'])[0]&0x80000000),'rewindPersistenceCases':256,'existingHighFlagsPreserved':True}
if 'victory' in meta:report.update(fanfareDuringDissolve=True,deathEffectsAfterHit=[hex(k) for tick,k in sounds if tick>0],nativeFlames=effects.count(32),nativeMotes=effects.count(1),modelFreesAfterThreeUpdates=frees[:5],victorySequenceRestoredBeforeHeart=True)
(out/'progress-tests.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
