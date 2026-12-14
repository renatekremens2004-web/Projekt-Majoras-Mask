"""Replace only the accepted V7 pad with a native-MM choir experiment.
Arguments: accepted V7 work folder, new choir stem folder, output folder.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,csv
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt
from scipy.ndimage import uniform_filter1d
accepted,native,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);R=44100
src=accepted/'music/Laboratory-Boss-MM-Loop.wav';_,base=wavfile.read(src);control=np.load(accepted/'music/choir-control.npz');old=control['pad'].astype(float);upper=control['upperGate'].astype(float);gain=float(control['masterGain']);analysis=json.loads((accepted/'source-analysis.json').read_text());start=round(analysis['loopNextStart']*22050);n=len(base)//2
_,a=wavfile.read(native/'voice-7.wav');a=a[start:start+n].astype(float)/32768;target=json.loads((accepted/'music/arrangement.json').read_text())['voices'][7]['originalRMS'];a*=target/max(np.sqrt(np.mean(a*a)),1e-10);new=resample_poly(a,2,1)
q=np.minimum(np.arange(len(base))*4//len(base),3);curve=uniform_filter1d(np.array([1.45,1.60,1,1])[q],round(.12*R),mode='wrap');new*=curve[:,None];new-=.15*upper[:,None]*sosfilt(butter(2,[800,2200],btype='bandpass',fs=R,output='sos'),new,axis=0);new*=1.15
candidate=base.astype(float)+(new-old)*gain;wavfile.write(out/'choir-input.wav',R,candidate.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'choir-input.wav'),'-af','alimiter=limit=0.85:attack=1:release=40:level=0:latency=1','-c:a','pcm_f32le',str(out/'choir-limited.wav')],check=True);(out/'choir-input.wav').unlink();_,limited=wavfile.read(out/'choir-limited.wav')
active=np.flatnonzero(np.max(abs(old)+abs(new),axis=1)>1e-7);first=max(0,int(active[0])-round(.04*R));last=min(len(base),int(active[-1])+round(.15*R));mask=np.zeros(len(base));mask[first:last]=1;fade=min(round(.04*R),last-first);mask[first:first+fade]=np.linspace(0,1,fade);fade=min(round(.12*R),last-first);mask[last-fade:last]=np.linspace(1,0,fade)
result=(base.astype(float)*(1-mask[:,None])+limited.astype(float)*mask[:,None]).astype(np.float32);assert np.array_equal(result[mask==0],base[mask==0]);assert np.isfinite(result).all()and abs(result).max()<.85001
wavfile.write(out/'Laboratory-Boss-MM-Loop.wav',R,result);(out/'choir-limited.wav').unlink();subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(out/'Laboratory-Boss-MM-Loop.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'Laboratory-Boss-MM-V8-Chor.mp3')],check=True)
length=round(min(28,last/R)*R);comparison=np.concatenate([base[:length],np.zeros((round(.35*R),2),np.float32),result[:length]]);wavfile.write(out/'compare.wav',R,comparison);subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'compare.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'V7-V8-Chor-Vergleich.mp3')],check=True);(out/'compare.wav').unlink()
def starts(path):
 rows=list(csv.DictReader(path.open()));cut=next((i for i in range(1,len(rows))if float(rows[i]['seconds'])<float(rows[i-1]['seconds'])-.1),len(rows));return [(round(float(a['seconds']),5),int(a['track']),int(a['key']))for a in rows[:cut]if a['event']=='start'and float(a['seconds'])<54.88]
assert starts(accepted/'native/events.csv')==starts(native/'events.csv')
r={'revision':'8 choir experiment','acceptedReference':7,'choir':'Original MM21:12 Vocal Aahs / Resonant Vocal Aahs','sourcePart':7,'originalHeldNotes':8,'choirRegister':'One octave below the previous high pad; 15 percent of its upper string color retained','choirOnlyGain':1.15,'otherSevenInstrumentAssignmentsUnchanged':True,'masterRescaled':False,'outsideChoirAndTailSampleExactToV7':True,'changedSeconds':[first/R,last/R],'crossfadeSeconds':[.04,.12],'nativeNoteStartsVerified':1400,'noNewMelodiesOrRhythms':True,'RMS':float(np.sqrt(np.mean(result*result))),'acceptedRMS':float(np.sqrt(np.mean(base*base))),'peak':float(abs(result).max()),'acceptedWavSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'resultWavSHA256':hashlib.sha256((out/'Laboratory-Boss-MM-Loop.wav').read_bytes()).hexdigest(),'comparisonOrder':'First V7 opening, then choir variant, identical playback gain'};(out/'arrangement.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
