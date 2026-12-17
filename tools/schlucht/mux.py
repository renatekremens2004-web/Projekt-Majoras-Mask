"""Mux one continuous native walk. Keep every frame and its original stereo audio."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import json
import subprocess
import sys
import re
import numpy as np


def run(*args):
    return subprocess.check_output(list(map(str,args)))


def mux(src,out):
    out.mkdir(exist_ok=True,parents=True)
    stats=json.loads((src/'proof.json').read_text())
    assert stats['entrance']==0x1a00 and stats['scene']==6
    assert stats['failedFrames']==stats['missingFrameCallbacks']==0
    assert stats['sampleCount']==stats['groundedVIs']
    assert stats['exitScene']==0x6f
    log=(src/'log').read_text()
    status=[tuple(map(int,m)) for m in re.findall(
        r'STATUS t=(\d+) hp=(\d+) cs=\d+ stage=(\d+) tick=(\d+) gameover=(\d+)',log)]
    assert all(not row[-1] for row in status)
    talk=next(t-tick*3 for t,h,stage,tick,_ in status if stage==1)
    flight=next(t-tick*3 for t,h,stage,tick,_ in status if stage==2)
    death=next(t for t,h,stage,tick,_ in status if h==0 and tick==48 and stage==2)
    assert 0<talk<flight<death<stats['sampleCount']
    assert all(not h for t,h,*_ in status if t>=death)
    exit_vi,hp=map(int,re.search(r'EXIT to=6f vi=(\d+) pos=.* health=(\d+)',log).groups())
    assert hp==status[0][1] and hp>0 and exit_vi>death
    stats.update(dialogueVI=talk,handVI=flight,impactVI=death,zeroHealth=True,arrivalCheckVI=exit_vi,restoredHealth=hp)
    assert stats['videoFrames']*3==stats['vis']
    assert stats['audioFrames']*4==(src/'audio.raw').stat().st_size
    with (src/'route.csv').open() as f:
        frames=list(csv.DictReader(f))
    # No player/camera pointer during scene teardown. Keep recording the fade.
    count=stats['videoFrames']
    missing=set(range(0,stats['vis'],3))-{int(r['vi'])for r in frames}
    assert len(missing)<25 and all(death<t<exit_vi for t in missing)
    assert frames[0]['mode']==frames[-1]['mode']=='0'
    assert float(frames[0]['z'])-min(float(r['z']) for r in frames if int(r['vi'])<death)>900
    up=[s for s in frames if s['mode']=='6']
    assert max(float(s['pitch']) for s in up)>55
    rate=44100
    fps=Fraction(count*rate,stats['audioFrames']).limit_denominator(10000)
    assert 16.5<float(fps)<16.8
    drift=max(abs(int(row['audio'])-rate*int(row['vi'])/3/float(fps)) for row in frames)/rate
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
    assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(v['nb_frames'])==count
    assert a['channels']==2 and (v['width'],v['height'])==(960,720)
    assert abs(float(a['duration'])-float(v['duration']))<.03
    assert 0<blob.find(b'moov')<blob.find(b'mdat')
    decoded=np.frombuffer(run('ffmpeg','-v','error','-i',dest,'-vn','-f','f32le','pipe:1'),'<f4')
    assert .05 < abs(decoded).max() < 1
    stats.update(videoSHA256=sha256(blob).hexdigest(),streams=meta['streams'],fastStart=True,
                 firstPersonSec=round(int(up[0]['audio'])/rate,3),maxPitchDeg=max(float(s['pitch']) for s in up),
                 maxClockOffsetSec=round(drift,4),peakDBFS=round(20*np.log10(float(abs(decoded).max())),2),
                 zFrom=float(frames[0]['z']),zTo=float(frames[-1]['z']))
    # A shorter, unbroken excerpt starting before the last two pages.
    start=(flight-315)/3/float(fps)
    clip=out/'Unter-Null-Finale-720p.mp4'
    run('ffmpeg','-v','error','-y','-ss',start,'-i',dest,
        '-c:v','libx264','-preset','fast','-threads','3','-crf','14',
        '-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart',clip)
    run('ffmpeg','-v','error','-xerror','-i',clip,'-f','null','-')
    stats.update(excerptSHA256=sha256(clip.read_bytes()).hexdigest(),
                 excerptStartSec=round(start,3),impactSec=round(death/3/float(fps),3))
    (out/'Rundgang.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
    for name,vi in [('Schlucht',234),('Augen',720),('Drahtgitter',630),('Joko-Klaas',477),('Vier',1350),('Hand',flight+85)]:
        run('ffmpeg','-v','error','-y','-ss',vi/3/float(fps),'-i',dest,
            '-frames:v','1',out/(name+'.png'))


if __name__=='__main__':
    mux(*map(Path,sys.argv[1:]))
