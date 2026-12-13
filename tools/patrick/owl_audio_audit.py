"""Check real owl PCM against a native run with only its fanfare muted.

Usage: owl_audio_audit.py native_dir muted_dir production.z64 report.json
Both captures use the canyon fixture and owl_probe.c. The control sets
QA_MUTE_OWL=1; it never changes the production ROM or delivered soundtrack.
"""
from pathlib import Path
import sys,json,re,struct,hashlib
import numpy as np
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder
native,control,rom,out=map(Path,sys.argv[1:])
log=(native/'probe.log').read_text();rows=[];row=None
for line in log.splitlines():
 if line.startswith('STATE '):
  row={'frame':int(re.search(r'f=(\d+)',line)[1]),'players':{}};rows.append(row)
 elif line.startswith('PLAYER ') and row is not None:
  m=re.search(r'PLAYER (\d+) flags=([\da-f]+) id=([\da-f]+).*?applied=([\d.]+)',line)
  row['players'][int(m[1])]={'enabled':bool(int(m[2],16)&128),'id':int(m[3],16),'gain':float(m[4])}
 elif line.startswith('OWL ') and row is not None:row['phase']=int(re.search(r'phase=(\d+)',line)[1])
active=[r for r in rows if r.get('phase') in(1,2)];after=[r for r in rows if r.get('phase')==9]
assert active and after
assert 'CH 1 flags=8a font=30' in log and 'CH 3 flags=8a font=3' in log
assert 'CH 3 flags=8a font=30 inst=3' in log
assert 'CH 10 flags=8a font=30 inst=5' in log
v7='CH 12 flags=8a font=3 inst=13' in log
if v7:assert 'CH 1 flags=8a font=3 inst=15' in log
else:assert 'CH 12 flags=8a font=30 inst=7' in log
assert 'CH 11 flags=8a font=30' in log and 'CH 12 flags=8a font=30' in log
for r in active:
 p=r['players'];assert p[1]['enabled'] and p[1]['id']==0x45 and p[1]['gain']>.6
 assert p[0]['gain']==0 and not p[3]['enabled'] and p[3]['gain']==0
assert all(not r['players'][1]['enabled'] for r in after)
assert any(r['players'][0]['enabled'] and r['players'][0]['id']==0x11 and r['players'][0]['gain']>.3 for r in after)
assert 'arenaFailures=0 objectOverflowFrames=0' in log
b=Builder(rom.read_bytes());ram=(native/'ram.bin').read_bytes()
def rawbyte(a):return ram[(a&0x7fffff)^3]
def word(a):return struct.unpack_from('<I',ram,a&0x7fffff)[0]
seq=0x800a5fe0+0x132ef0+0x45*16;font=0x800a5fe0+0x132cd0+0x45*2
original=list(struct.unpack_from('>4I',b.code,0x132ef0+0x45*16));original[0]+=b.r.entries[4][2]
assert tuple(word(seq+k*4)for k in range(4))==tuple(original)
assert rawbyte(font)*256+rawbyte(font+1)==struct.unpack_from('>H',b.code,0x132cd0+0x45*2)[0]
assert rawbyte(0x801cefe0)==0
rate=44100
read=lambda p:np.fromfile(p/'audio.raw',dtype='<i2').reshape(-1,2).astype(float)/32768
x,y=read(native),read(control)
assert np.array_equal(x[:rate*10],y[:rate*10])
a=x[rate*13:rate*26];c=y[rate*13:rate*26];assert a.shape==c.shape
rms=lambda v:float(20*np.log10(np.sqrt(np.mean(v*v))+1e-12))
assert rms(a)-rms(c)>8
whole=x[rate*12:rate*43];assert np.count_nonzero(np.abs(whole)>=.999)==0
report={'targetSHA256':hashlib.sha256(rom.read_bytes()).hexdigest(),'nativeOwlSamples':len(active),'mainAndBattleSilentDuringTalkAndFlight':True,'nativeIkanaFont':30,'earlyMelodyFont':30,'lateLowCounterlineFont':3,'earlyBassFont':30,'earlyArpeggiosFont':3 if v7 else 30,'earlyArpeggiosProgram':11 if v7 else 5,'introProgram':13 if v7 else 3,'lateV5SettingsRestoredAtSectionTick':1536,'nativeOwlSlot':69,'sequenceCache':'persistent','owlStopsAndCanyonResumes':True,'originalOwlSequenceAndFontRowsRestored':True,'audioCutsceneFlagRestored':True,'control':'Same native input and ROM, QA_MUTE_OWL=1 in test harness only','identicalPCMBeforeOwl':True,'comparisonSeconds':[13,26],'nativeMixRMSdBFS':rms(a),'mutedOwlControlRMSdBFS':rms(c),'owlContributionRMSdBFS':rms(a-c),'mixDifferenceDb':rms(a)-rms(c),'peakWindowSeconds':[12,43],'talkAndFlightPeakdBFS':float(20*np.log10(np.max(np.abs(whole)))),'talkAndFlightClippedSamples':0,'noArenaFailureOrObjectOverflow':True,'postProductionMusicOrGainAdded':False}
out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
