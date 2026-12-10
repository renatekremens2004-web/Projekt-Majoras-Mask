"""DS timbres lead the mix; retained MM organ, driven original bass and a sub drawbar.
All pitches, note onsets and note lengths come from the supplied original sequence.
"""
from pathlib import Path
import sys,json,subprocess
from collections import defaultdict,deque
import numpy as np,mido
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
P,source,sf,previous=map(Path,sys.argv[1:]);P.mkdir(parents=True,exist_ok=True)
score=mido.MidiFile(source);rate=44100;length=2352000;render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'
notes=defaultdict(list);playing=defaultdict(deque);t=0
for e in score:
 t+=e.time
 if e.type=='note_on'and e.velocity:playing[(e.channel,e.note)].append((t,e.velocity))
 elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
  a,v=playing[(e.channel,e.note)].popleft();notes[e.channel].append((a,t,e.note,v))
assert sum(map(len,notes.values()))==1385 and all(not q for q in playing.values())

def band(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a)
 if hi:a=sosfilt(butter(2,hi,fs=rate,btype='lowpass',output='sos'),a)
 return a

def active(a):
 n=2205;x=a[:len(a)//n*n].reshape(-1,n);energy=np.sqrt(np.mean(x*x,axis=1));return float(np.percentile(energy[energy>energy.max()*.16],70))

def level(a,target):return a*(target/max(active(a),1e-10))

def sample_stem(ch):
 path=P/f'ds-{ch}.wav'
 if not path.exists():
  m=mido.MidiFile(type=1,ticks_per_beat=score.ticks_per_beat);m.tracks=[score.tracks[0].copy(),score.tracks[ch+1].copy()]
  # Keep the low-velocity answering notes present, without flattening the accents.
  for e in m.tracks[1]:
   if e.type=='note_on'and e.velocity:e.velocity=round(127*(e.velocity/127)**(.84 if ch not in(3,8)else .94))
  mid=path.with_suffix('.mid');m.save(mid);subprocess.run([sys.executable,str(render),str(mid),str(sf),str(path)],check=True,stdout=subprocess.DEVNULL)
 rr,a=wavfile.read(path);assert rr==rate;a=a.astype(float).mean(1)/32767*json.loads(path.with_suffix('.json').read_text())['original_peak']/.92
 out=np.zeros(length);out[:min(length,len(a))]=a[:length]
 if len(a)>length:out[:min(length,len(a)-length)]+=a[length:length*2]
 return out

target={0:.130,1:.155,2:.140,3:.042,4:.115,5:.155,6:.135,7:.205,8:.145};stems={};report={}
for ch in range(9):
 a=sample_stem(ch);dry=a.copy();ref=active(a)
 # The old quiet substitute basses are replaced by the two actual DS bass parts.
 lo={0:60,1:100,2:55,3:1900,4:100,5:100,6:300,7:28,8:30}[ch];hi={0:4200,1:8500,2:7500,3:11500,4:7500,5:8500,6:10000,7:2200,8:11000}[ch]
 a=band(a,lo,hi);a=level(a,1)
 # Moderate parallel drive preserves each sample's attack and recognisable texture.
 drive={0:1.55,1:1.20,2:1.10,3:.7,4:1.65,5:1.25,6:1.1,7:1.8,8:1.05}[ch]
 shaped=np.tanh(a*drive);shaped=level(shaped,1);a=.68*a+.32*shaped
 mm_fraction={1:.18,2:.68,4:.15,5:.18}.get(ch,0)
 if mm_fraction:
  old=np.load(previous/f'final-stem-{ch}.npy').astype(float);old=level(old,1)
  a=(1-mm_fraction)*level(a,1)+mm_fraction*old
 if ch in(1,5):a+=.12*level(band(a,850,3600),1)
 if ch==4:a+=.10*level(band(a,650,2100),1)
 a=level(a,target[ch]);stems[ch]=a;np.save(P/f'stem-{ch}.npy',a.astype(np.float32))
 report[ch]={'originalDSProgram':next(e.program for e in score.tracks[ch+1]if e.type=='program_change'),'originalNotes':len(notes[ch]),'DSIsCoreTimbre':ch!=2,'retainedMMFraction':mm_fraction,'activeRMS':target[ch],'parallelDrive':drive,'sourceActiveRMS':ref}
# The same original bass line supplies a sub oscillator, as in the approved laboratory.
sub=np.zeros(length)
for start,stop,key,vel in notes[7]:
 onset=round(start*rate);duration=max(1,round((stop-start)*rate));release=round(.055*rate);n=duration+release;tt=np.arange(n)/rate
 hz=440*2**((key-12-69)/12);ph=2*np.pi*hz*tt;env=np.minimum(tt/.008,1)*(1-np.clip((np.arange(n)-duration)/release,0,1));wave=np.sin(ph)+.25*np.sin(2*ph)+.12*np.sin(3*ph);signal=wave*env*(vel/127)**.8
 off=onset%length;first=min(n,length-off);sub[off:off+first]+=signal[:first]
 if first<n:sub[:n-first]+=signal[first:]
sub=level(band(sub,27,210),.220);duck=np.ones(length)
for a,z,key,v in notes[8]:
 if key==60:
  n=round(.13*rate);idx=(round(a*rate)+np.arange(n))%length;duck[idx]=np.minimum(duck[idx],1-.11*np.exp(-np.arange(n)/rate/.042))
bass=(stems[0]+stems[7]+sub)*duck
# Keep the dense score dry and immediate. Only a small room reflection, not a pad wash.
wet=stems[1]+stems[5]+stems[6];amb=np.roll(wet,round(rate*.046))*.025+np.roll(wet,round(rate*.078))*.015
mix=sum(a for ch,a in stems.items()if ch not in(0,7))+bass+amb
wavfile.write(P/'premaster.wav',rate,mix.astype(np.float32))
# Control the largest percussion peaks so they cannot turn every other part down.
subprocess.run(['ffmpeg','-v','error','-y','-i',str(P/'premaster.wav'),'-af','acompressor=threshold=0.26:ratio=2.3:attack=9:release=85:knee=2.5:makeup=1.35,alimiter=limit=0.78:attack=5:release=65:level=0:latency=1','-c:a','pcm_f32le',str(P/'limited.wav')],check=True)
rr,mix=wavfile.read(P/'limited.wav');assert rr==rate and len(mix)==length
# Match the approved laboratory's body level while retaining headroom for game SFX.
gain=.190/float(np.sqrt(np.mean(mix.astype(float)**2)));mix=mix.astype(float)*min(gain,.78/max(abs(mix)))
wavfile.write(P/'Bull-Worm-DS-Druck.wav',rate,mix.astype(np.float32))
score.save(P/'Bull-Worm-Original.mid')
r={'originalNotes':1385,'pitchesOnsetsDurationsUnchanged':True,'newComposedLines':0,'bassSubDrawbarSemitones':-12,'bassUsesOriginalDSPrograms':[9,12],'originalDSAllNinePartsRetained':True,'MMOrganRetained':True,'softNoteVelocityExponent':.84,'mixStrategy':'Original DS samples in foreground, retained MM keyboard/organ, driven original bass plus same-line sub drawbar; peak compression instead of whole-piece peak normalization','roles':report,'loopSeconds':length/rate,'peak':float(abs(mix).max()),'RMS':float(np.sqrt(np.mean(mix**2))),'RMSperSecond':[float(np.sqrt(np.mean(mix[i:i+rate]**2)))for i in range(0,length,rate)]};(P/'arrangement.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2)[:2500])
