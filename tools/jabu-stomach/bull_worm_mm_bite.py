"""Bull Worm: original score, exclusively original MM samples, assertive part balance.
Restores the earlier MM 11:1 riff and 11:2/3:13 colors; new strings/key replies.
The DS file supplies notes/groove only. No DS audio and no generated oscillators.
"""
from pathlib import Path
import sys,json,subprocess
import mido,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
P,source,sf,patchfile=map(Path,sys.argv[1:]);P.mkdir(parents=True,exist_ok=True);patches=json.loads(patchfile.read_text());score=mido.MidiFile(source);rate=44100;length=2352000
render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'
roles={0:[('11:1',1)],1:[('11:2',1)],2:[('3:10',1)],4:[('3:13',1)],5:[('19:1',1)],6:[('11:0',1)],7:[('19:0',.80),('29:5',.20)]}

def band(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a)
 if hi:a=sosfilt(butter(2,hi,fs=rate,btype='lowpass',output='sos'),a)
 return a

def active(a):
 n=2205;energy=np.sqrt(np.mean(a[:len(a)//n*n].reshape(-1,n)**2,axis=1));return float(np.percentile(energy[energy>energy.max()*.16],70))
def level(a,g):return a*(g/max(active(a),1e-10))
def layer(ch,patch,transpose=0,drumkey=None):
 path=P/f'MM-{ch}-{patch.replace(":","-")}-{transpose}-{drumkey}.wav'
 if not path.exists():
  m=mido.MidiFile(type=1,ticks_per_beat=score.ticks_per_beat);track=mido.MidiTrack();events=[];at=0
  for e in score.tracks[ch+1]:
   at+=e.time
   if e.type in('note_on','note_off'):
    if drumkey is not None and e.note!=drumkey:continue
    e=e.copy(note=60 if drumkey is not None else e.note+transpose)
    if e.type=='note_on'and e.velocity:e.velocity=round(127*(e.velocity/127)**(.84 if ch not in(3,8)else .94))
   elif e.type=='program_change':e=e.copy(program=patches[patch])
   elif e.type=='end_of_track':continue
   events.append((at,e))
  cursor=0
  for at,e in events:track.append(e.copy(time=at-cursor));cursor=at
  m.tracks=[score.tracks[0].copy(),track];mid=path.with_suffix('.mid');m.save(mid)
  subprocess.run([sys.executable,str(render),str(mid),str(sf),str(path)],check=True,stdout=subprocess.DEVNULL)
 rr,a=wavfile.read(path);assert rr==rate;a=a.astype(float).mean(1)/32767*json.loads(path.with_suffix('.json').read_text())['original_peak']/.92
 out=np.zeros(length);out[:min(length,len(a))]=a[:length]
 if len(a)>length:out[:min(length,len(a)-length)]+=a[length:length*2]
 return out

target={0:.155,1:.175,2:.150,3:.045,4:.145,5:.170,6:.155,7:.215,8:.160};stems={};details={}
for ch in range(9):
 if ch==3:a=layer(ch,'3:151',drumkey=60);used=[('3:drum23',1)]
 elif ch==8:
  a=sum(level(layer(ch,p,drumkey=k),g)for k,p,g in[(60,'3:138',1.0),(61,'3:148',.92),(62,'3:151',.43)]);used=[('3:drum10',1),('3:drum20',.92),('3:drum23',.43)]
 else:a=sum(level(layer(ch,p),g)for p,g in roles[ch]);used=roles[ch]
 a=band(a,{0:65,1:100,2:55,3:1900,4:90,5:100,6:260,7:28,8:30}[ch],{0:4600,1:8200,2:7600,3:11000,4:7800,5:6500,6:9500,7:2400,8:10500}[ch]);a=level(a,1)
 drive={0:1,1:1,2:1.35,3:.9,4:1,5:1.6,6:1.35,7:2.4,8:1.25}[ch];wet=level(np.tanh(a*drive),1);a=a if ch in(0,1,4) else .75*a+.25*wet
 if ch in(1,5):a+=.18*level(band(a,850 if ch==1 else 600,3600 if ch==1 else 2800),1)
 if ch in(4,6):a+=.12*level(band(a,1100,4300),1)
 a=level(a,target[ch]);stems[ch]=a;np.save(P/f'stem-{ch}.npy',a.astype(np.float32));details[ch]={'MMsources':used,'activeRMS':target[ch],'parallelDrive':drive}
# Sub register is another rendering of the MM bass sample, following the original bass notes.
sub=level(band(layer(7,'19:0',transpose=-12),27,220),.220)
# Kick-triggered space, using the existing kick onsets only.
duck=np.ones(length);at=0
for e in score.tracks[9]:
 at+=e.time
 if e.type=='note_on'and e.velocity and e.note==60:
  n=round(.13*rate);idx=(round(at/48*60/90*rate)+np.arange(n))%length;duck[idx]=np.minimum(duck[idx],1-.11*np.exp(-np.arange(n)/rate/.042))
bass=(stems[0]+stems[7]+sub)*duck;wet=stems[1]+stems[5]+stems[6];amb=np.roll(wet,round(rate*.046))*.025+np.roll(wet,round(rate*.078))*.015
mix=sum(a for ch,a in stems.items()if ch not in(0,7))+bass+amb;wavfile.write(P/'premaster.wav',rate,mix.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(P/'premaster.wav'),'-af','acompressor=threshold=0.26:ratio=2.3:attack=9:release=85:knee=2.5:makeup=1.35,alimiter=limit=0.78:attack=5:release=65:level=0:latency=1','-c:a','pcm_f32le',str(P/'limited.wav')],check=True)
rr,mix=wavfile.read(P/'limited.wav');assert rr==rate and len(mix)==length;mix=mix.astype(float);mix*=min(.190/np.sqrt(np.mean(mix**2)),.78/max(abs(mix)))
wavfile.write(P/'Bull-Worm-MM-Biss.wav',rate,mix.astype(np.float32))
notes=sum(e.type=='note_on'and e.velocity>0 for t in score.tracks for e in t);assert notes==1385
r={'originalNotes':notes,'sourceAudio':'Only decoded original MM PAL Rev 1 samples, including every percussion sound','DSAudioUsed':False,'generatedOscillatorAudioUsed':False,'sourceROM_SHA256':'f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297','scorePitchesOnsetsDurationsUnchanged':True,'newComposedLines':0,'MMBassSubDrawbarSemitones':-12,'restoredEarlierTimbres':['voice0 11:1','voice1 11:2','voice4 3:13'],'organLabelCorrection':'Earlier 11:0 identification was unsupported; exact earlier instrument choices restored instead' ,'roles':details,'loopSeconds':length/rate,'peak':float(abs(mix).max()),'RMS':float(np.sqrt(np.mean(mix**2))),'RMSperSecond':[float(np.sqrt(np.mean(mix[i:i+rate]**2)))for i in range(0,length,rate)]};(P/'arrangement.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2)[:2500])
