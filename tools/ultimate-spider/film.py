"""Mux one uninterrupted PAL run, measure the cue in the decoded game audio."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
from fractions import Fraction
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

def call(*args):
    return subprocess.check_output(list(map(str,args)))

run,win,out=map(Path,sys.argv[1:])
log=(run/'log').read_text()
proof=json.loads((run/'proof.json').read_text())
assert proof['variant']==9 and proof['failedFrames']==0 and proof['defeatFlag'] and proof['maxHealth']==272 and proof['heartCollectedFlag']
end=dict((k,int(v))for k,v in re.findall(r'(\w+)=(\d+)',log.split('COMPLETE ')[1].splitlines()[0]))
assert end['guards'] and end['dodges'] and end['pursuits'] and end['hits']==24
assert (run/'audio.raw').stat().st_size==4*end['audioFrames']
# Drop only the boot and the introductory area pan. Keep the entire sequence
# starting from player control. Use the actual 44100 Hz sample clock throughout.
drop=200
frames=proof['videoFrames']-drop
rate=44100
fps=Fraction(end['videoFrames']*rate,end['audioFrames']).limit_denominator(10000)
cut=round(drop*rate/fps)
offset=proof['recordStart']+3*drop
assert offset<proof['begin'] and 16.5<float(fps)<16.8
seconds=lambda f:round((f-offset)/(3*float(fps)),3)
out.mkdir(exist_ok=True,parents=True)
dest=out/'Termina-Spinne-Finale-720p.mp4'
call('ffmpeg','-v','error','-y','-i',run/'video.mp4','-f','s16le','-ar',rate,'-ac',2,'-i',run/'audio.raw',
     '-map','0:v','-map','1:a','-vf',f'trim=start_frame={drop},settb=1/44100,setpts=N*44100*{fps.denominator}/{fps.numerator}',
     '-af',f'atrim=start_sample={cut},asetpts=PTS-STARTPTS,volume=-2dB',
     '-c:v','libx264','-preset','fast','-threads','3','-crf','15','-r',fps,'-pix_fmt','yuv420p',
     '-c:a','aac','-b:a','224k','-movflags','+faststart',dest)
meta=json.loads(call('ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,r_frame_rate,duration,sample_rate,channels','-of','json',dest))
v,a=meta['streams']
blob=dest.read_bytes()
assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(v['nb_frames'])==frames
assert abs(float(a['duration'])-float(v['duration']))<.03
assert 0<blob.find(b'moov')<blob.find(b'mdat')
# Locate the actual samples of the MM fanfare inside the emulated game mix.
# The WAV below is a reference for measurement only, never a mux input.
x=np.frombuffer(call('ffmpeg','-v','error','-i',dest,'-vn','-f','f32le','-ac',1,'-ar',rate,'pipe:1'),dtype='<f4').astype(float)
sr,raw=wavfile.read(win)
assert sr==rate
y=raw.astype(float).mean(1)
at=round((seconds(end['music'])-1)*rate)
r=x[at:at+6*rate]
segments=[]
for k in range(0,3200,400):
    part=y[round(k*rate/1000):round((k+300)*rate/1000)]
    cc=correlate(r,part,mode='valid')
    j=abs(cc).argmax()
    segments.append([float(round((at+j)/rate-k/1000,4)),float(round(np.corrcoef(r[j:j+len(part)],part)[0,1],4))])
assert max(t for t,c in segments)-min(t for t,c in segments)<.015 and min(c for t,c in segments)>.38,segments
start=float(np.median([t for t,c in segments]))
assert seconds(end['pickup'])-start>4.5
proof.update(end)
proof.update(capture='Mupen64Plus Next, GLideN64, PAL Rev 1, scripted pad input, private starting save only',
   normalCamera=True,continuous=True,videoStartVI=offset,gameAudioGainDB=-2,rawSampleRate=rate,
   encounterSec=seconds(proof['begin']),deathSec=seconds(proof['dead']),cueAudioSec=start,heartSec=seconds(end['pickup']),
   measuredCueOnsetAndCorrelation=segments,streams=meta['streams'],outputFrames=frames,faststart=True,
   bossRevision=9,sha256=hashlib.sha256(blob).hexdigest())
(out/'Kampf-Nativ.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
