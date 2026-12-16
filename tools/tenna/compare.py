"""Static loudness matching of complete finite cues or one full Tenna loop."""
from pathlib import Path
import json,subprocess,sys
import numpy as np
from scipy.io import wavfile

def run(*a):
    return subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-y',*map(str,a)],
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
def loud(file):
    s=run('-i',file,'-af','loudnorm=I=-15:TP=-1:LRA=11:print_format=json','-f','null','-').stderr.decode()
    d=json.JSONDecoder().raw_decode(s[s.rfind('{'):])[0]
    return np.array([float(d[k]) for k in ('input_i','input_tp')])
def encode(p,y):
    wav=out/'temp.wav'
    wavfile.write(wav,44100,y.astype('f'))
    run('-i',wav,'-c:a','libmp3lame','-b:a','224k',p)
def decode(p):
    return np.frombuffer(run('-i',p,'-ar',44100,'-ac',2,'-f','f32le','pipe:1').stdout,dtype='<f4').reshape(-1,2)
def db(d):
    return 10**(d/20)
ref,src,out=map(Path,sys.argv[1:4])
title=sys.argv[4]
revision=int(sys.argv[5]) if len(sys.argv)>5 else 3
order=[f'V{revision-1}',f'V{revision}']
out.mkdir(parents=True,exist_ok=True)
repeat=2 if title=='Tenna' else 1
y=decode(src).copy()
x=decode(ref)[:len(y)]
assert abs(len(x)-len(y))<100
x=np.pad(x,((0,len(y)-len(x)),(0,0)))
preview=out/(title+f'-MM-{order[1]}.mp3')
encode(preview,np.tile(y,(repeat,1)))
baseline=loud(ref)
sample=loud(preview)
gain=min(baseline[0]-sample[0],-.55-sample[1])
# Only level-match the downloadable preview. Native cue mixer has its own gain.
if repeat==2:
    y*=db(gain)
    wavfile.write(out/'Tenna-MM-Loop.wav',44100,y.astype('f'))
    encode(preview,np.tile(y,(repeat,1)))
else:encode(preview,y*db(gain))
current=loud(preview)
data=[x,decode(preview)[:len(y)]]
for j,t in enumerate(data):wavfile.write(out/f'm{j}.wav',44100,t.astype('f'))
measured=np.array([loud(out/f'm{j}.wav') for j in range(2)])
level=min(-14,*measured[:,0])
gains=level-measured[:,0]
gap=np.zeros((round(44100*.4),2))
cmp=out/(title+f'-{order[0]}-{order[1]}.mp3')
for iteration in range(3):
    encode(cmp,np.concatenate((data[0]*db(gains[0]),gap,data[1]*db(gains[1]))))
    decoded=decode(cmp)
    for j,t in enumerate((decoded[:len(x)],decoded[-len(y):])):wavfile.write(out/f'm{j}.wav',44100,t.astype('f'))
    new=np.array([loud(out/f'm{j}.wav') for j in range(2)])
    if abs(new[0,0]-new[1,0])<=.08:break
    gains+=level-new[:,0]
report=dict(title=title,order=order,previewLUFS=[baseline[0],current[0]],previewTruePeakDBTP=current[1],
            comparisonLUFS=new[:,0].tolist(),perVersionSeconds=len(x)/44100,gapSeconds=.4,staticGainDB=gains.tolist())
assert abs(new[0,0]-new[1,0])<.13 and current[1]<0 and abs(current[0]-baseline[0])<.28,report
(out/'match.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
