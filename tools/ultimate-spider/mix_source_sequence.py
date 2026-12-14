"""Mix the source-driven MM stems and verify 1400 native note events.
Arguments: render work folder, native DS reference folder.
"""
import json,csv,subprocess,re,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
root,reference=map(Path,sys.argv[1:3]);revision=int(sys.argv[3])if len(sys.argv)>3 else 5;out=root/'music';out.mkdir(exist_ok=True);analysis=json.loads((root/'source-analysis.json').read_text());sr=22050;refstart=round(analysis['loopStart']*sr);start=round(analysis['loopNextStart']*sr);n=round(analysis['nativeLoopSeconds']*sr);N=n*2;mix=np.zeros((N,2));details=[]
for i in range(8):
 _,ref=wavfile.read(reference/f'voice-{i}.wav');_,a=wavfile.read(root/f'native/voice-{i}.wav');ref=ref[refstart:refstart+n].astype(float)/32768;a=a[start:start+n].astype(float)/32768
 target=np.sqrt(np.mean(ref*ref));a*=target/max(np.sqrt(np.mean(a*a)),1e-10)
 # Preserve the source's hierarchy and literal sequencer articulation first.
 mix+=resample_poly(a,2,1);details.append({'track':i,'originalRMS':float(target),'MMRMS':float(np.sqrt(np.mean(a*a))),'peak':float(abs(a).max())})
# A bounded master retains room for native combat sound effects.
mix*=.24/np.sqrt(np.mean(mix*mix));wavfile.write(out/'input.wav',44100,mix.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'input.wav'),'-af','alimiter=limit=0.85:attack=1:release=40:level=0:latency=1','-c:a','pcm_f32le',str(out/'Laboratory-Boss-MM-Loop.wav')],check=True);(out/'input.wav').unlink();_,mix=wavfile.read(out/'Laboratory-Boss-MM-Loop.wav');mix*=min(.22733420133590698/max(np.sqrt(np.mean(mix*mix)),1e-10),.85/max(abs(mix).max(),1e-10))if revision==6 else 1;wavfile.write(out/'Laboratory-Boss-MM-Loop.wav',44100,mix.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(out/'Laboratory-Boss-MM-Loop.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/f'Laboratory-Boss-MM-V{revision}.mp3')],check=True)
def starts(p):
 rows=list(csv.DictReader(p.open()));cut=next((i for i in range(1,len(rows))if float(rows[i]['seconds'])<float(rows[i-1]['seconds'])-.1),len(rows));return [(round(float(a['seconds']),5),int(a['track']),int(a['key']))for a in rows[:cut]if a['event']=='start'and float(a['seconds'])<54.88]
x=starts(reference/'events.csv');y=starts(root/'native/events.csv');assert x==y and len(x)==1400
report={'revision':revision,'source':'SEQ_Laboratory_Boss_Battle_theme','sourceSequenceRenderedDirectly':True,'sourceNotes':1400,'sourceVoices':8,'originalNativeNoteStartsAndPitchesVerified':True,'nativeSequencerControlsRetained':['tempo','ADSR','note gates','panning LFO','16-channel allocation'],'allAudibleSamplesFromMajorasMask':True,'audibleDSSamples':False,'originalVoiceRMSRatiosRetained':True,'newComposedNotes':0,'renderedSecondNativeLoopForContinuousTails':True,'loopSeconds':len(mix)/44100,'masterRMS':float(np.sqrt(np.mean(mix*mix))),'peak':float(abs(mix).max()),'sourceAnalysis':analysis,'mapping':json.loads((root/'mapping.json').read_text()),'voices':details}
(out/'arrangement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
