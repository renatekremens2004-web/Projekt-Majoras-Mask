"""Keep the complete DS score; voice each part with original MM samples."""
from pathlib import Path
import sys,json,subprocess,math
import mido,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
src,font,patchfile,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);patches=json.loads(patchfile.read_text());score=mido.MidiFile(src);rate=44100;seconds=3072/48*495868/1e6;length=round(seconds*rate)
render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'
def band(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a)
 if hi:a=sosfilt(butter(2,hi,fs=rate,btype='lowpass',output='sos'),a)
 return a
def active(a):
 e=np.sqrt(np.mean(a[:len(a)//2205*2205].reshape(-1,2205)**2,axis=1));return float(np.percentile(e[e>max(e)*.12],70))
def level(a,g):return a*g/max(active(a),1e-10)
def layer(ch,patch,transpose=0,key=None):
 path=out/f'{ch}-{patch.replace(":","-")}-{transpose}-{key}.wav';events=[];at=0
 if not path.exists():
  for e in score.tracks[ch+1]:
   at+=e.time
   if e.type in('note_on','note_off'):
    if key is not None and e.note!=key:continue
    e=e.copy(note=60 if key is not None else e.note+transpose)
   if e.type=='program_change':e=e.copy(program=patches[patch])
   if e.type=='end_of_track':continue
   if e.type=='control_change'and e.control==7:e=e.copy(value=110)
   events.append((at,e))
  tr=mido.MidiTrack();prev=0;tr.append(mido.Message('program_change',channel=ch,program=patches[patch]))
  for t,e in events:tr.append(e.copy(time=t-prev));prev=t
  tr.append(mido.MetaMessage('end_of_track',time=max(0,3072-prev)));m=mido.MidiFile(ticks_per_beat=48);m.tracks=[score.tracks[0].copy(),tr];m.save(path.with_suffix('.mid'))
  subprocess.run([sys.executable,str(render),str(path.with_suffix('.mid')),str(font),str(path)],check=True,stdout=subprocess.DEVNULL)
 rr,a=wavfile.read(path);assert rr==rate;a=a.astype(float).mean(1)/32767*json.loads(path.with_suffix('.json').read_text())['original_peak']/.92
 dst=np.zeros(length);dst[:min(len(a),length)]=a[:length]
 if len(a)>length:dst[:min(length,len(a)-length)]+=a[length:length*2]
 return dst
roles={1:[('3:11',.80),('19:1',.20)],2:[('8:5',.82),('3:7',.18)],3:[('3:13',1.)],4:[('3:5',1.)],5:[('8:7',1.)],7:[('19:6',.72),('3:8',.28)]}
target={0:.095,1:.23,2:.23,3:.14,4:.17,5:.16,6:.13,7:.19};stems={};report={}
for ch in range(8):
 if ch==0:a=layer(ch,'32:136',key=60);used=[('32:136',1)]
 elif ch==6:a=level(layer(ch,'32:138',key=60),.70)+level(layer(ch,'32:151',key=61),.38);used=[('32:138',.70),('32:151',.38)]
 else:a=sum(level(layer(ch,p),g)for p,g in roles[ch]);used=roles[ch]
 a=band(a,{0:30,1:220,2:40,3:180,4:220,5:240,6:100,7:350}[ch])
 if ch in(1,4,5,7):a-=.15*band(a,250,650)
 a=level(a,target[ch]);stems[ch]=a;np.save(out/f'stem-{ch}.npy',a.astype(np.float32));report[ch]={'MMsources':used,'activeRMS':active(a),'originalAttacks':sum(e.type=='note_on'and e.velocity>0 for e in score.tracks[ch+1])}
sub=level(band(layer(2,'19:0',-12),28,105),.075)
left=np.zeros(length);right=np.zeros(length)
for ch,a in stems.items():
 pan={0:0,1:-.09,2:0,3:-.23,4:.24,5:.14,6:.06,7:.31}[ch];left+=a*math.sqrt((1-pan)/2);right+=a*math.sqrt((1+pan)/2)
left+=sub*.707;right+=sub*.707;mix=np.column_stack([left,right]);wavfile.write(out/'premaster.wav',rate,mix.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'premaster.wav'),'-af','alimiter=limit=0.85:attack=3:release=65:level=0:latency=1','-c:a','pcm_f32le',str(out/'limited.wav')],check=True)
rr,mix=wavfile.read(out/'limited.wav');gain=min(.17/np.sqrt(np.mean(mix**2)),.80/abs(mix).max());mix*=gain;wavfile.write(out/'Patrick-MM-Loop.wav',rate,mix.astype(np.float32));loops=np.concatenate([mix,mix]);wavfile.write(out/'Patrick-MM-Preview.wav',rate,loops.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'Patrick-MM-Preview.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'Patrick-MM.mp3')],check=True)
r={'sourceSequence':'SEQ_Space_action_minigame_theme','originalNotes':450,'originalVoices':8,'originalTimingAndPitchesPreserved':True,'additionalSubFollowsOriginalBassOnly':True,'newComposedMelodies':0,'MMOriginalSamplesOnly':True,'DSAudioImported':False,'secondsPerLoop':seconds,'peak':float(abs(mix).max()),'RMS':float(np.sqrt(np.mean(mix**2))),'parts':report};(out/'arrangement.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
