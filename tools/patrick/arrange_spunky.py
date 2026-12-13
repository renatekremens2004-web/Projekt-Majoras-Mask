"""Restore the DS breakbeat groove and short attacks with original MM samples."""
from pathlib import Path
from struct import unpack_from as u,pack_into
import sys,json,math,subprocess,hashlib
import mido,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
src,font,patchfile,reference,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
patches=json.loads(patchfile.read_text());score=mido.MidiFile(src);rate=44100;spt=495868/48/1e6;seconds=3072*spt;length=round(seconds*rate)
render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'
# Short releases are essential for the written 70–130 ms stabs. No bowed strings.
sf=bytearray(font.read_bytes());chunks={}
def scan(a,z):
 while a+8<=z:
  tag=bytes(sf[a:a+4]);n=u('<I',sf,a+4)[0]
  if tag==b'LIST':scan(a+12,a+8+n)
  else:chunks[tag]=(a+8,n)
  a+=8+n+(n&1)
scan(12,len(sf));ins,bags,gens=(chunks[k][0]for k in(b'inst',b'ibag',b'igen'))
for patch,index in patches.items():
 release=.04 if patch.startswith('32:')else .055 if patch in('3:5','3:6','29:0')else .075
 a=u('<H',sf,ins+index*22+20)[0];z=u('<H',sf,ins+(index+1)*22+20)[0]
 for bag in range(a,z):
  x=u('<H',sf,bags+bag*4)[0];y=u('<H',sf,bags+(bag+1)*4)[0]
  for g in range(x,y):
   if u('<H',sf,gens+g*4)[0]==38:pack_into('<h',sf,gens+g*4+2,round(1200*math.log2(release)))
sfpath=out/'MM-Spunky.sf2';sfpath.write_bytes(sf)
def band(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a)
 if hi:a=sosfilt(butter(2,hi,fs=rate,btype='lowpass',output='sos'),a)
 return a
def active(a):
 e=np.sqrt(np.mean(a[:len(a)//2205*2205].reshape(-1,2205)**2,axis=1));return float(np.percentile(e[e>max(e)*.12],70))
def level(a,g):return a*g/max(active(a),1e-10)
def layer(ch,patch,transpose=0,key=None,events_override=None,label=''):
 path=out/f'{ch}-{patch.replace(":","-")}-{transpose}-{key}{label}.wav';events=[];at=0
 if not path.exists():
  for e in events_override if events_override is not None else score.tracks[ch+1]:
   at+=e.time
   if e.type in('note_on','note_off'):
    if key is not None and e.note!=key:continue
    e=e.copy(note=60 if key is not None else e.note+transpose)
   if e.type=='program_change':e=e.copy(program=patches[patch])
   if e.type=='end_of_track':continue
   events.append((at,e))
  tr=mido.MidiTrack();prev=0;tr.append(mido.Message('program_change',channel=ch,program=patches[patch]))
  for t,e in events:tr.append(e.copy(time=t-prev));prev=t
  tr.append(mido.MetaMessage('end_of_track',time=max(0,3072-prev)));m=mido.MidiFile(ticks_per_beat=48);m.tracks=[score.tracks[0].copy(),tr];m.save(path.with_suffix('.mid'))
  subprocess.run([sys.executable,str(render),str(path.with_suffix('.mid')),str(sfpath),str(path)],check=True,stdout=subprocess.DEVNULL)
 rr,a=wavfile.read(path);assert rr==rate;a=a.astype(float).mean(1)/32767*json.loads(path.with_suffix('.json').read_text())['original_peak']/.92
 dst=np.zeros(length);dst[:min(len(a),length)]=a[:length]
 if len(a)>length:dst[:min(length,len(a)-length)]+=a[length:length*2]
 return dst
# Program 21 in this particular DS bank is a two-second breakbeat recording,
# not a tom. Read only its rhythm envelope; its sample audio is never mixed.
ref=reference.read_bytes();sh=ref.find(b'shdr')+8;sm=ref.find(b'smpl')+8
_,a,z,_,_,sr,*_=u('<20sIIIIIBbHH',ref,sh+27*46);groove=np.frombuffer(ref,dtype='<i2',offset=sm+a*2,count=z-a).astype(float)/32768
assert 1.99<(z-a)/sr<2.01
energy=np.array([np.sqrt(np.mean(v*v))for v in np.array_split(groove,16)])
vel=np.clip(np.sqrt(energy/energy.max())*100+20,35,120).astype(int);events=[]
for bar in range(16):
 for step,v in enumerate(vel):
  tick=bar*192+step*12;events.extend([(tick,mido.Message('note_on',channel=0,note=60,velocity=int(v))),(tick+3,mido.Message('note_off',channel=0,note=60,velocity=0))])
track=mido.MidiTrack();previous=0
for tick,e in sorted(events,key=lambda p:p[0]):track.append(e.copy(time=tick-previous));previous=tick
stems={}
stems[0]=level(band(layer(0,'32:151',events_override=track,label='-source-groove'),1800),.052)
# Bright plucked keys and mallet attacks replace the slow string dyads.
stems[1]=level(layer(1,'8:0'),.115)+level(layer(1,'3:13'),.070)
bass=layer(2,'8:5');bass+=.3*band(bass,600,2200)
stems[2]=level(band(bass,30),.245)+level(band(layer(2,'19:0',-12),28,105),.042)
stems[3]=level(band(layer(3,'29:0'),160),.145)
answer=band(layer(4,'3:5'),250);answer_gain=.14/active(answer);stems[4]=answer*answer_gain
stems[5]=level(band(layer(5,'8:0'),250),.073)+level(band(layer(5,'3:15'),1000),.022)
stems[6]=level(layer(6,'32:138',key=60),.145)+level(layer(6,'32:148',key=61),.13)
# This is the written echo of voice 4. Keep its original velocity decay and the
# same gain as voice 4; separately normalising it made it louder than its source.
stems[7]=band(layer(7,'3:5'),250)*answer_gain
mix=np.zeros((length,2))
for ch,a in stems.items():
 np.save(out/f'stem-{ch}.npy',a.astype(np.float32));pan={0:.08,1:-.12,2:0,3:.17,4:-.06,5:.25,6:0,7:.32}[ch]
 mix[:,0]+=a*math.sqrt((1-pan)/2);mix[:,1]+=a*math.sqrt((1+pan)/2)
# Leave transient headroom and the original rests; no brickwall or per-bar gain.
gain=min(.12/np.sqrt(np.mean(mix**2)),.80/abs(mix).max());mix*=gain
wavfile.write(out/'Patrick-MM-Loop.wav',rate,mix.astype(np.float32));wavfile.write(out/'Patrick-MM-Preview.wav',rate,np.concatenate([mix,mix]).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'Patrick-MM-Preview.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'Patrick-MM.mp3')],check=True)
report={'revision':2,'sourceSequence':'SEQ_Space_action_minigame_theme','sourceMidiSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'originalNotes':450,'originalVoices':8,'originalMelodicTimingPitchesVelocitiesPreserved':True,'sourceDrumLoopRebuiltWithMMSamples':True,'sourceGrooveSixteenthVelocities':vel.tolist(),'originalKickAndSnareMappedSeparately':True,'writtenEchoUsesSameGainAsItsSource':True,'MMOriginalSamplesOnly':True,'DSAudioImported':False,'secondsPerLoop':seconds,'peak':float(abs(mix).max()),'RMS':float(np.sqrt(np.mean(mix**2))),'limiter':False,'parts':{str(k):{'activeRMS':active(a),'RMS':float(np.sqrt(np.mean(a*a)))}for k,a in stems.items()}}
(out/'arrangement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
