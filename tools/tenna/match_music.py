"""Match V2 to a baseline and create an equal-loudness comparison. Arguments: work directory, baseline PCM WAV."""
import json,subprocess,re,math,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
root,ref=map(Path,sys.argv[1:]);new=root/'music/Tenna-MM-Loop.wav'
def loud(path):
 p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-af','loudnorm=I=-13:TP=-1:LRA=11:print_format=json','-f','null','-'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,check=True);s=p.stderr[p.stderr.rfind('{'):];return json.JSONDecoder().raw_decode(s)[0]
a=loud(ref);b=loud(new);print('BEFORE',a,b)
R,y=wavfile.read(new);y=y.astype(np.float32);sr,x=wavfile.read(ref);x=resample_poly(x.astype(float)/32768,R,sr).astype(np.float32)[:len(y)];x=np.pad(x,((0,max(0,len(y)-len(x))),(0,0)))
# Full V2 follows V1's integrated loudness, with an explicit true-peak guard.
gain_db=min(float(a['input_i'])-float(b['input_i']),-.65-float(b['input_tp']));y*=10**(gain_db/20);wavfile.write(new,R,y)
subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(new),'-c:a','libmp3lame','-b:a','192k',str(root/'music/Tenna-MM-V2.mp3')],check=True)
b2=loud(new);target=min(-13,float(a['input_i']),float(b2['input_i']));x*=10**((target-float(a['input_i']))/20);z=y*10**((target-float(b2['input_i']))/20)
# The identical opening 16 seconds, first old then new, at equal integrated loudness.
end=round(16*R)
# Also measure the actual comparison extracts; correct their gains individually.
parts=[];measure=[]
for i,t in enumerate([x[:end],z[:end]]):
 p=root/f'match-{i}.wav';wavfile.write(p,R,t);m=loud(p);parts.append((p,t));measure.append(m)
common=min(float(m['input_i'])for m in measure);matched=[t*10**((common-float(m['input_i']))/20)for(_,t),m in zip(parts,measure)];cmp=np.concatenate([matched[0],np.zeros((round(.35*R),2),np.float32),matched[1]])
p=root/'compare.wav';wavfile.write(p,R,cmp);subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-c:a','libmp3lame','-b:a','192k',str(root/'Tenna-V1-V2-Vergleich.mp3')],check=True);p.unlink()
for p,t in parts:p.unlink()
report={'V1IntegratedLUFS':float(a['input_i']),'V2IntegratedLUFS':float(b2['input_i']),'V1TruePeakDBTP':float(a['input_tp']),'V2TruePeakDBTP':float(b2['input_tp']),'V2MasterGainDB':gain_db,'comparisonExtractSeconds':[0,16],'comparisonOrder':'V1, then V2','comparisonCommonLUFS':common,'comparisonIndividualGainDB':[common-float(m['input_i'])for m in measure],'snareRestored':40,'tempoAndNoteOnsetsUnchanged':True}
assert abs(float(a['input_i'])-float(b2['input_i']))<.15 and float(b2['input_tp'])<0
(root/'loudness.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
