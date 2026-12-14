"""Mix the source-driven MM stems and verify 1400 native note events.
Arguments: render work folder, native DS reference folder.
"""
import json,csv,subprocess,re,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt
from scipy.ndimage import uniform_filter1d
root,reference=map(Path,sys.argv[1:3]);revision=int(sys.argv[3])if len(sys.argv)>3 else 5;out=root/'music';out.mkdir(exist_ok=True);analysis=json.loads((root/'source-analysis.json').read_text());sr=22050;refstart=round(analysis['loopStart']*sr);start=round(analysis['loopNextStart']*sr);n=round(analysis['nativeLoopSeconds']*sr);N=n*2;mix=np.zeros((N,2));details=[];parts={}
phrase_gains={0:[.93,.93,.88,.90],1:[1.80,1.70,1.45,1.60],2:[1.50,1.65,1.40,1.60],3:[1.30,1.35,1.30,1.40],4:[1.65,1.75,1.25,1.65],5:[1,1,1.60,1.55],6:[1.50,1.60,1.25,1.65],7:[1.45,1.60,1,1]}
for i in range(8):
 refpath=reference/f'voice-{i}.wav';_,a=wavfile.read(root/f'native/voice-{i}.wav');a=a[start:start+n].astype(float)/32768
 if refpath.exists():
  _,ref=wavfile.read(refpath);ref=ref[refstart:refstart+n].astype(float)/32768;target=np.sqrt(np.mean(ref*ref))
 else:target=float(json.loads((reference/'levels.json').read_text())[str(i)])
 a*=target/max(np.sqrt(np.mean(a*a)),1e-10)
 # Preserve the source's hierarchy and literal sequencer articulation first.
 y=resample_poly(a,2,1)
 if revision>=7:
  q=np.minimum(np.arange(N)*4//N,3);curve=np.array(phrase_gains[i])[q];curve=uniform_filter1d(curve,round(.12*44100),mode='wrap');y*=curve[:,None];parts[i]=y
 else:mix+=y
 details.append({'track':i,'originalRMS':float(target),'MMRMS':float(np.sqrt(np.mean(y*y))),'peak':float(abs(y).max()),'phraseRoleGains':phrase_gains[i]if revision>=7 else None})
if revision>=7:
 def band(a,low,high):return sosfilt(butter(2,[low,high],btype='bandpass',fs=44100,output='sos'),a,axis=0)
 def active(a):
  e=uniform_filter1d(np.abs(a).mean(1),round(.018*44100),mode='wrap');return np.clip(e/max(np.quantile(e,.75),1e-8),0,1)
 counter=np.maximum(active(parts[4]),active(parts[6]));late=active(parts[5]);upper=active(parts[6])
 # Give the written figures space in their own bands rather than lowering whole parts.
 for i in(0,1,2):parts[i]-=.16*counter[:,None]*band(parts[i],1500,4500)
 for i in(2,7):parts[i]-=.15*upper[:,None]*band(parts[i],800,2200)
 for i in(0,2):parts[i]-=.22*late[:,None]*band(parts[i],220,950)
 mix=sum(parts.values())
 for i in parts:details[i]['sectionRMS']=[float(np.sqrt(np.mean(a*a)))for a in np.array_split(parts[i],4)]
 if '--choir-controls-only'in sys.argv or '--save-choir-controls'in sys.argv:
  np.savez_compressed(out/'choir-control.npz',pad=parts[7].astype(np.float32),low=parts[5].astype(np.float32),upperGate=upper.astype(np.float32),masterGain=np.array(.24/np.sqrt(np.mean(mix*mix))))
  print('Saved accepted V7 pad contribution and master gain')
  if '--choir-controls-only'in sys.argv:sys.exit(0)
# A bounded master retains room for native combat sound effects.
mix*=.24/np.sqrt(np.mean(mix*mix));wavfile.write(out/'input.wav',44100,mix.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'input.wav'),'-af','alimiter=limit=0.85:attack=1:release=40:level=0:latency=1','-c:a','pcm_f32le',str(out/'Laboratory-Boss-MM-Loop.wav')],check=True);(out/'input.wav').unlink();_,mix=wavfile.read(out/'Laboratory-Boss-MM-Loop.wav');mix*=min(.22733420133590698/max(np.sqrt(np.mean(mix*mix)),1e-10),.85/max(abs(mix).max(),1e-10))if revision>=6 else 1;wavfile.write(out/'Laboratory-Boss-MM-Loop.wav',44100,mix.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(out/'Laboratory-Boss-MM-Loop.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/f'Laboratory-Boss-MM-V{revision}.mp3')],check=True)
def starts(p):
 rows=list(csv.DictReader(p.open()));cut=next((i for i in range(1,len(rows))if float(rows[i]['seconds'])<float(rows[i-1]['seconds'])-.1),len(rows));return [(round(float(a['seconds']),5),int(a['track']),int(a['key']))for a in rows[:cut]if a['event']=='start'and float(a['seconds'])<54.88]
x=starts(reference/'events.csv');y=starts(root/'native/events.csv');assert x==y and len(x)==1400
report={'revision':revision,'source':'SEQ_Laboratory_Boss_Battle_theme','sourceSequenceRenderedDirectly':True,'sourceNotes':1400,'sourceVoices':8,'originalNativeNoteStartsAndPitchesVerified':True,'nativeSequencerControlsRetained':['tempo','ADSR','note gates','panning LFO','16-channel allocation'],'allAudibleSamplesFromMajorasMask':True,'audibleDSSamples':False,'originalVoiceRMSRatiosRetained':revision<7,'newComposedNotes':0,'renderedSecondNativeLoopForContinuousTails':True,'loopSeconds':len(mix)/44100,'masterRMS':float(np.sqrt(np.mean(mix*mix))),'peak':float(abs(mix).max()),'sourceAnalysis':analysis,'mapping':json.loads((root/'mapping.json').read_text()),'voices':details,'wholePhraseOrchestration':revision>=7,'foregroundRoles':['main octave hits','dissonant short chords','both fast counterfigures','low second-half line']if revision>=7 else None}
(out/'arrangement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
