"""Mux one uninterrupted PAL run, measure the cue in the decoded game audio."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
from fractions import Fraction
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
from death_sound import falling_chord

def call(*args):
    return subprocess.check_output(list(map(str,args)))

run,win,out=map(Path,sys.argv[1:])
log=(run/'log').read_text()
proof=json.loads((run/'proof.json').read_text())
assert proof['variant']==9 and proof['failedFrames']==0 and proof['defeatFlag'] and proof['maxHealth']==272 and proof['heartCollectedFlag']
end=dict((k,int(v))for k,v in re.findall(r'(\w+)=(\d+)',log.split('COMPLETE ')[1].splitlines()[0]))
assert end['guards'] and end['dodges'] and end['pursuits'] and end['hits']==30
swarm={k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',log.split('SWARM ')[1].splitlines()[0])}
assert proof['begin']<swarm['start']<swarm['first']<swarm['second']<swarm['end']<proof['dead']
assert swarm['hatched']==24 and swarm['peak']>=16 and swarm['kills']>0 and swarm['contacts']>0
assert log.count('phase=11 age=')==1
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
swarm.update({k+'Sec':seconds(swarm[k]) for k in ('start','first','second','end')})
keys=[swarm['startSec']-3,swarm['endSec']+3,seconds(proof['dead'])-4]
out.mkdir(exist_ok=True,parents=True)
dest=out/'Termina-Spinne-Finale-720p.mp4'
call('ffmpeg','-v','error','-y','-i',run/'video.mp4','-f','s16le','-ar',rate,'-ac',2,'-i',run/'audio.raw',
     '-map','0:v','-map','1:a','-vf',f'trim=start_frame={drop},settb=1/44100,setpts=N*44100*{fps.denominator}/{fps.numerator}',
     '-af',f'atrim=start_sample={cut},asetpts=PTS-STARTPTS,volume=-2dB',
     '-c:v','libx264','-preset','fast','-threads','3','-crf','15','-r',fps,'-pix_fmt','yuv420p',
     '-force_key_frames',','.join(map(str,keys)),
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
flames=seconds(end['flames'])
gone=seconds(end['modelGone'])
assert 0<start-flames<.30 and gone-start>2, (flames,start,gone)
# In this fixed controller route, the flame first emerges on the left
# below the carapace. Use the actual encoded pixels, not the spawn time,
# to tell whether the opening attack coincides with its appearance.
first=round(flames*float(fps))-2
pixels=call('ffmpeg','-v','error','-ss',str((first-.2)/float(fps)),'-i',dest,
            '-frames:v','12','-vf','crop=260:170:100:336','-pix_fmt','rgb24','-f','rawvideo','-')
rgb=np.frombuffer(pixels,dtype=np.uint8).reshape(12,170,260,3)
r,g,b=rgb.transpose(3,0,1,2)
bright=((r>212)&(g>192)&(b>112)&(b<216)).sum(axis=(1,2))
visible=np.flatnonzero(bright>160)
assert len(visible)>1 and visible[0]>0,bright
fireFrame=first+int(visible[0])
visibleSec=fireFrame/float(fps)
# Occlusion by the legs varies with the slope. Require the same V4 audio
# timing and an onset within two PAL rendering frames of visible fire.
assert .15<start-flames<.29 and abs(visibleSec-start)<2/float(fps), (visibleSec,start,bright)
assert seconds(end['pickup'])-start>4.5
sfx=[k for f,k in re.findall(r'SFX f=(\d+) id=([0-9a-f]+)',log) if int(f)>=proof['dead']-1]
assert '3885' in sfx and '3878' in sfx and not {'28d5','28a7','28e1'}.intersection(sfx),sfx
tail=falling_chord(x,rate,flames)
assert tail['longestRunSec']<.75,tail
proof.update(end)
proof.update(brood=swarm,health=60,retreatSec=[seconds(int(f)) for f in re.findall(r'ROUTE f=(\d+) phase=5 ',log)])
assert len(proof['retreatSec'])==end['pursuits']
proof.update(capture='Mupen64Plus Next, GLideN64, PAL Rev 1, scripted pad input, private starting save only',
   normalCamera=True,continuous=True,videoStartVI=offset,gameAudioGainDB=-2,rawSampleRate=rate,
   encounterSec=seconds(proof['begin']),deathSec=seconds(proof['dead']),cueAudioSec=start,heartSec=seconds(end['pickup']),
   firstVisibleFlameFrame=fireFrame,firstVisibleFlameSec=round(visibleSec,4),
   cueMinusVisibleFlameMs=round((start-visibleSec)*1000,1),
   firstFlameUpdateSec=flames,bodyHiddenSec=gone,cueMinusFlameUpdateSec=round(start-flames,4),
   selectedSfxAtAndAfterDeath=sfx,fallingChordTest=tail,
   measuredCueOnsetAndCorrelation=segments,streams=meta['streams'],outputFrames=frames,faststart=True,
   bossRevision=9,sha256=hashlib.sha256(blob).hexdigest())
# Quick listening link copied from the preceding keyframe. Verify every
# compressed video and audio packet against the full recording.
def packets(path,stream):
    data=json.loads(call('ffprobe','-v','error','-select_streams',stream,
                         '-show_packets','-show_entries','packet=pts_time,flags,data_hash',
                         '-show_data_hash','sha256','-of','json',path))
    return data['packets']
clip=out/'Termina-Spinne-Schluss-720p.mp4'
video=packets(dest,'v')
key=max(float(p['pts_time']) for p in video if 'K' in p['flags'] and float(p['pts_time'])<proof['deathSec']-.75)
call('ffmpeg','-v','error','-y','-ss',str(key+.0001),'-i',dest,'-map','0:v','-map','0:a',
     '-c','copy','-movflags','+faststart',clip)
audio=packets(dest,'a')
def verify_excerpt(path,ending):
    for stream,full in [('v',video),('a',audio)]:
        part=packets(path,stream)
        assert part
        hashes=[p['data_hash'] for p in full]
        chunk=[p['data_hash'] for p in part]
        # Audio may contain repeated packets, so anchor on the whole block.
        assert any(chunk==hashes[j:j+len(chunk)] and (not ending or j+len(chunk)==len(full))
                   for j,h in enumerate(hashes) if h==chunk[0])
    data=path.read_bytes()
    assert 0<data.find(b'moov')<data.find(b'mdat')
    return hashlib.sha256(data).hexdigest()
proof.update(excerptStartSec=key,excerptPacketsIdentical=True,excerptSHA256=verify_excerpt(clip,True))
short=out/'Termina-Spinne-Brut-720p.mp4'
key=max(float(p['pts_time']) for p in video if 'K' in p['flags'] and float(p['pts_time'])<swarm['startSec']-1)
call('ffmpeg','-v','error','-y','-ss',str(key+.0001),'-i',dest,'-map','0:v','-map','0:a',
     '-t',str(swarm['endSec']+3-key),'-c','copy','-movflags','+faststart',short)
proof.update(broodExcerptStartSec=key,broodExcerptSHA256=verify_excerpt(short,False))
(out/'Kampf-Nativ.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
