"""Reproduce V8 losslessly, then replace only source track 5 with low MM choir.
Arguments: V7 work directory, V8 bank directory, output, render-mm executable, SDAT."""
from pathlib import Path
import sys,json,hashlib,subprocess,csv
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt
from scipy.ndimage import uniform_filter1d
v7,v8,out=map(Path,sys.argv[1:4]);binary,sdat=sys.argv[4:6];out.mkdir(parents=True,exist_ok=True);R=44100
src=v7/'music/Laboratory-Boss-MM-Loop.wav';assert hashlib.sha256(src.read_bytes()).hexdigest()=='15ac361ad2e94ea41d2d4924807fc1ddc1b6de9b305db1312a97b6b18c41423f'
_,base=wavfile.read(src);control=np.load(v7/'music/choir-control.npz');gain=float(control['masterGain']);upper=control['upperGate'].astype(float);analysis=json.loads((v7/'source-analysis.json').read_text());start=round(analysis['loopNextStart']*22050);n=len(base)//2
q=np.minimum(np.arange(len(base))*4//len(base),3)
def stem(bank,track,gains,folder):
 folder.mkdir(exist_ok=True)
 subprocess.run([binary,sdat,str(bank),str(folder),'112',str(track)],check=True)
 p=folder/f'voice-{track}.wav';_,a=wavfile.read(p);p.unlink();a=a[start:start+n].astype(float)/32768
 target=json.loads((v7/'music/arrangement.json').read_text())['voices'][track]['originalRMS'];a*=target/max(np.sqrt(np.mean(a*a)),1e-10)
 y=resample_poly(a,2,1);y*=uniform_filter1d(np.array(gains)[q],round(.12*R),mode='wrap')[:,None]
 return y
def limit(a):
 p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','pipe:0','-af','alimiter=limit=0.85:attack=1:release=40:level=0:latency=1','-f','f32le','pipe:1'],input=a.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True)
 return np.frombuffer(p.stdout,dtype='<f4').reshape(-1,2)
def replace(base,new,old,late=False):
 limited=limit(base.astype(float)+(new-old)*gain)
 active=np.flatnonzero(np.max(abs(old)+abs(new),axis=1)>1e-7)
 first=max(0,int(active[0])-round(.04*R));last=min(len(base),int(active[-1])+round(.15*R));first=max(first,round(27.30*R)) if late else first;mask=np.zeros(len(base));mask[first:last]=1
 fade=min(round(.04*R),last-first);mask[first:first+fade]=np.linspace(0,1,fade)
 if last<len(base) or late:
  fade=min(round(.12*R),last-first);mask[last-fade:last]=np.linspace(1,0,fade)
 result=(base.astype(float)*(1-mask[:,None])+limited.astype(float)*mask[:,None]).astype(np.float32)
 assert np.array_equal(result[mask==0],base[mask==0]);assert np.isfinite(result).all() and abs(result).max()<.85001
 return result,first,last
new=stem(v8/'MM-bank.bin',7,[1.45,1.60,1,1],out/'pad');new-=.15*upper[:,None]*sosfilt(butter(2,[800,2200],btype='bandpass',fs=R,output='sos'),new,axis=0);new*=1.15
base,_,_=replace(base,new,control['pad'].astype(float))
# Match the published V8 master, including its original end fade.
# Its choir ends before the loop boundary, so replace() follows the same fade path.
p=out/'V8-Reproduced.wav';wavfile.write(p,R,base)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='8e70d099c7237262fb79dd7705a1034bb8b844e323c13978a404dc8734c09d0d'
p.unlink()
new=stem(out/'MM-bank.bin',5,[1,1,1.60,1.55],out/'low');new*=1.05
result,first,last=replace(base,new,control['low'].astype(float),late=True)
assert first/R>27 and np.array_equal(base[:int(27*R)],result[:int(27*R)])
p=out/'Laboratory-Boss-MM-Loop.wav';wavfile.write(p,R,result)
subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(p),'-c:a','libmp3lame','-b:a','192k',str(out/'Laboratory-Boss-MM-V9-Tiefer-Chor.mp3')],check=True)
a,b=round(25*R),round(44*R);compare=np.concatenate([base[a:b],np.zeros((round(.35*R),2),np.float32),result[a:b]])
p=out/'compare.wav';wavfile.write(p,R,compare);subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-c:a','libmp3lame','-b:a','192k',str(out/'V8-V9-Tiefer-Chor-Vergleich.mp3')],check=True);p.unlink()
r={'revision':9,'acceptedReference':8,'changedSourceTrack':5,'originalSourceProgram':8,'nativeOriginalNotesPerLoop':64,'choir':'MM21:12 Vocal Aahs, one octave lower','retainedAttackColor':'15 percent MM22:2','otherSevenInstrumentAssignmentsUnchanged':True,'V8MasterLosslesslyReproducedAndVerified':True,'first27SecondsSampleExactToV8':True,'masterRescaled':False,'changedSeconds':[first/R,last/R],'choirRoleGain':1.05,'RMS':float(np.sqrt(np.mean(result*result))),'referenceRMS':float(np.sqrt(np.mean(base*base))),'peak':float(abs(result).max()),'comparisonOrder':'V8 seconds 25–44, then V9 seconds 25–44','allSamplesFromMM':True,'newComposedNotes':0}
(out/'arrangement.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
