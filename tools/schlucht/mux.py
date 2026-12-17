"""Mux one continuous native walk. Keep every frame and its original stereo audio."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import json
import subprocess
import sys
import numpy as np


def run(*args):
    return subprocess.check_output(list(map(str,args)))


def mux(src,out):
    out.mkdir(exist_ok=True,parents=True)
    stats=json.loads((src/'proof.json').read_text())
    assert stats['entrance']==0x1a00 and stats['scene']==6
    assert stats['failedFrames']==stats['missingFrameCallbacks']==0
    assert stats['sampleCount']==stats['vis']==stats['groundedVIs']
    assert stats['videoFrames']*3==stats['vis']
    assert stats['audioFrames']*4==(src/'audio.raw').stat().st_size
    with (src/'route.csv').open() as f:
        frames=list(csv.DictReader(f))
    assert len(frames)==stats['videoFrames']
    assert all(int(s['vi'])==3*j for j,s in enumerate(frames))
    assert frames[0]['mode']==frames[-1]['mode']=='0'
    assert float(frames[0]['z'])-float(frames[-1]['z'])>1200
    up=[s for s in frames if s['mode']=='6']
    assert max(float(s['pitch']) for s in up)>55
    rate=44100
    fps=Fraction(len(frames)*rate,stats['audioFrames']).limit_denominator(10000)
    assert 16.5<float(fps)<16.8
    drift=max(abs(int(row['audio'])-rate*i/float(fps)) for i,row in enumerate(frames))/rate
    assert drift<.09,drift
    dest=out/'Unter-Null-720p.mp4'
    run('ffmpeg','-v','error','-y','-i',src/'video.mp4','-f','s16le','-ar',rate,
        '-ac',2,'-i',src/'audio.raw','-map','0:v','-map','1:a',
        '-vf',f'settb=1/44100,setpts=N*44100*{fps.denominator}/{fps.numerator}',
        '-c:v','libx264','-preset','fast','-threads','3','-crf','14','-r',fps,
        '-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart',dest)
    run('ffmpeg','-v','error','-xerror','-i',dest,'-f','null','-')
    meta=json.loads(run('ffprobe','-v','error','-show_entries',
        'stream=codec_name,width,height,nb_frames,r_frame_rate,duration,sample_rate,channels','-of','json',dest))
    v,a=meta['streams']
    blob=dest.read_bytes()
    assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(v['nb_frames'])==len(frames)
    assert a['channels']==2 and (v['width'],v['height'])==(960,720)
    assert abs(float(a['duration'])-float(v['duration']))<.03
    assert 0<blob.find(b'moov')<blob.find(b'mdat')
    decoded=np.frombuffer(run('ffmpeg','-v','error','-i',dest,'-vn','-f','f32le','pipe:1'),'<f4')
    assert .05 < abs(decoded).max() < 1
    stats.update(videoSHA256=sha256(blob).hexdigest(),streams=meta['streams'],fastStart=True,
                 firstPersonSec=round(int(up[0]['audio'])/rate,3),maxPitchDeg=max(float(s['pitch']) for s in up),
                 maxClockOffsetSec=round(drift,4),peakDBFS=round(20*np.log10(float(abs(decoded).max())),2),
                 zFrom=float(frames[0]['z']),zTo=float(frames[-1]['z']))
    (out/'Rundgang.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
    for name,vi in [('Schlucht',150),('Augen',486),('Drahtgitter',312)]:
        run('ffmpeg','-v','error','-y','-ss',vi/3/float(fps),'-i',dest,
            '-frames:v','1',out/(name+'.png'))


if __name__=='__main__':
    mux(*map(Path,sys.argv[1:]))
