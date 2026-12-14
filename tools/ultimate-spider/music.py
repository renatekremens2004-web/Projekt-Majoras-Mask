"""Preserve every DS voice; render a dramatic MM-only orchestration for native streaming."""
import json,sys,subprocess,math
from pathlib import Path
import mido,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
src,font,patchfile,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);score=mido.MidiFile(src);patches=json.loads(patchfile.read_text());rate=44100;length=round(score.length*rate)
render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'
def rms(a):
 e=np.sqrt(np.mean(a[:len(a)//2205*2205].reshape(-1,2205)**2,axis=1));return float(np.percentile(e[e>max(e.max()*.12,1e-10)],70))
def level(a,g):return a*g/max(rms(a),1e-9)
def band(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a)
 if hi:a=sosfilt(butter(2,hi,fs=rate,btype='lowpass',output='sos'),a)
 return a
reports=[]
def stem(part,patch,transpose=0,key=None):
 path=out/f'{part}-{patch.replace(":","-")}-{transpose}-{key}.wav';tr=mido.MidiTrack();tr.append(mido.Message('program_change',channel=0,program=patches[patch]));at=prev=0;notes=0
 for e in score.tracks[part]:
  at+=e.time
  if e.is_meta or e.type not in('note_on','note_off','pitchwheel','control_change'):continue
  if e.type in('note_on','note_off'):
   if key is not None and e.note!=key:continue
   e=e.copy(note=60 if key is not None else e.note+transpose);notes+=e.type=='note_on'and e.velocity>0
  if e.type=='control_change'and e.control in(7,11):e=e.copy(value=max(80,e.value))
  tr.append(e.copy(channel=0,time=at-prev));prev=at
 tr.append(mido.MetaMessage('end_of_track',time=max(0,max(sum(e.time for e in t)for t in score.tracks)-prev)));m=mido.MidiFile(ticks_per_beat=score.ticks_per_beat);m.tracks=[score.tracks[0].copy(),tr];m.save(path.with_suffix('.mid'))
 subprocess.run([sys.executable,str(render),str(path.with_suffix('.mid')),str(font),str(path)],check=True,stdout=subprocess.DEVNULL)
 rr,a=wavfile.read(path);a=a.astype(float).mean(1)/32767;dst=np.zeros(length);dst[:min(len(a),length)]=a[:length]
 if len(a)>length:dst[:min(length,len(a)-length)]+=a[length:length*2]
 reports.append({'part':part,'MMpatch':patch,'octave':transpose,'notes':notes,'key':key});return dst
roles={1:[('8:5',.8),('19:0',.2)],2:[('3:11',.75),('19:6',.25)],3:[('19:1',.7),('3:13',.3)],5:[('3:5',1)],6:[('8:7',1)],7:[('3:13',.7),('3:11',.3)],8:[('19:6',1)]};targets={1:.23,2:.23,3:.17,4:.17,5:.18,6:.18,7:.19,8:.17};stems={}
for part in range(1,9):
 if part==4:
  keys=sorted({e.note for e in score.tracks[part]if e.type=='note_on'and e.velocity});a=sum(level(stem(part,'32:136'if k==keys[0]else'32:138',key=k),1 if k==keys[0]else .85)for k in keys)
 else:a=sum(level(stem(part,p),g)for p,g in roles[part])
 a=band(a,30 if part==1 else 140 if part in(2,3,5,7,8)else 80);stems[part]=level(a,targets[part])
sub=level(band(stem(1,'19:0',-12),28,105),.09);mix=np.zeros((length,2))
for part,a in stems.items():
 pan={1:0,2:-.08,3:.2,4:0,5:-.22,6:.16,7:-.2,8:.25}[part];mix[:,0]+=a*math.sqrt((1-pan)/2);mix[:,1]+=a*math.sqrt((1+pan)/2)
mix+=sub[:,None]*.707;wavfile.write(out/'premaster.wav',rate,mix.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'premaster.wav'),'-af','alimiter=limit=0.85:attack=3:release=65:level=0:latency=1','-c:a','pcm_f32le',str(out/'limited.wav')],check=True)
rr,mix=wavfile.read(out/'limited.wav');mix*=min(.18/np.sqrt(np.mean(mix**2)),.80/abs(mix).max());wavfile.write(out/'Laboratory-Boss-MM-Loop.wav',rate,mix.astype(np.float32));wavfile.write(out/'preview.wav',rate,np.concatenate([mix,mix]).astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'preview.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'Laboratory-Boss-MM.mp3')],check=True)
report={'source':'SEQ_Laboratory_Boss_Battle_theme','sourceNotes':sum(e.type=='note_on'and e.velocity>0 for t in score.tracks for e in t),'sourceVoices':8,'originalTimingAndPitchesPreserved':True,'additionalSubFollowsBassOnly':True,'onlyOriginalMMSamples':True,'loopSeconds':score.length,'peak':float(abs(mix).max()),'RMS':float(np.sqrt(np.mean(mix**2))),'layers':reports};(out/'arrangement.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
