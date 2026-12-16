"""Articulate the three cymbals using PCM decoded from MM font 32.

Index 23 is brighter and decays earlier than 16. The long shimmer of the
38 family is reserved for the crash. Hi-hats share a choke group, crashes
are independent. No synthetic noise or unseeded performance variations.
"""
import json, math
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from scipy.io import wavfile

def stats(x,rate):
    energy=np.square(x,dtype=float).cumsum()
    assert energy[-1]>0
    p=np.abs(np.fft.rfft(x))**2
    return dict(lengthMs=round(1000*len(x)/rate,2),
                energy90Ms=round(1000*np.searchsorted(energy,.90*energy[-1])/rate,2),
                energy99Ms=round(1000*np.searchsorted(energy,.99*energy[-1])/rate,2),
                centroidHz=round(float(np.average(np.fft.rfftfreq(len(x),1/rate),weights=p))))

def play(folder,score,rate,length,sec,out,audits):
    folder=Path(folder)
    meta=json.loads((folder/'source.json').read_text())
    assert meta['rom_sha256']=='f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'
    regions={i['program']:i['regions'][0] for i in json.loads((folder/'instruments.json').read_text()) if i['font']==32 and 'nativeDrum' in i}
    samples=json.loads((folder/'samples.json').read_text())
    # Native program (128 + drum index), pan, per-hit peak.
    parts={42:(151,.63,.30),46:(144,.63,.425),49:(164,.34,.575)}
    pcm={};report={};isolated={}
    for prog in (144,148,151,164):
        r=regions[prog];idx=r['sample'];s=samples[idx]
        assert not s['looped']
        raw=np.load(folder/f'{idx}.npy')[:s['loop_end']].astype(float)/32768
        x=resample_poly(raw,rate,round(32000*r['tuning']))
        pcm[prog]=x/max(abs(x))
        report[prog]=dict(sampleOffset=s['sample_addr'],tuning=r['tuning'],**stats(x,rate))
    assert len({report[p]['sampleOffset'] for p,_,_ in parts.values()})==3
    tick=0;events=[]
    for msg in score.tracks[8]:
        tick+=msg.time
        if msg.type=='note_on' and msg.velocity and msg.note in parts:
            events.append((round(tick*sec*rate),msg.note,msg.velocity,tick))
    hats=[at for at,k,_,_ in events if k in (42,46)]
    output=np.zeros((length,2),float)
    hits=[];lastHatEnd=0
    for at,k,vel,tick in events:
        prog,pan,peak=parts[k];x=pcm[prog].copy()
        step=tick/score.ticks_per_beat
        # The MIDI uses identical velocities. Bring out the pulse, play
        # the in-between strokes more softly and let the next pedal close.
        strong=abs(step-round(step))<.04
        if k!=49:
            assert at>=lastHatEnd
            nextHit=next((t for t in hats if t>at),hats[0]+length)
            gate=(.094 if strong else .071) if k==42 else .435
            n=min(round(gate*rate),nextHit-at-round(.003*rate),len(x))
            x=x[:n]
            if k==42:
                x*=np.exp(-np.arange(n)/(rate*(.039 if strong else .028)))
                peak*=1.08 if strong else .80
            fade=min(n,round(rate*(.018 if k==42 else .028)))
            x[-fade:]*=np.cos(np.linspace(0,np.pi/2,fade))**2
            lastHatEnd=at+n
        else:
            x*=1+.55*(1.-np.exp(-np.arange(len(x))/(.08*rate)))
            x[-round(.045*rate):]*=np.linspace(1.,0.,round(.045*rate))
        x*=peak*vel/80
        isolated.setdefault(k,x.copy())
        dest=(at+np.arange(len(x)))%length
        output[dest]+=x[:,None]*np.sqrt([1-pan,pan])
        hits.append({'key':k,'startFrame':at,'frames':len(x),'velocity':vel})
    for k,(prog,pan,peak) in parts.items():
        count=sum(h['key']==k for h in hits)
        assert count=={42:72,46:4,49:4}[k]
        audits.append(dict(sourceTrack=8,MMpatch=f'32:{prog}',drumSourceKey=k,notes=count,
                           drumHitTimesPreserved=True,pan=pan,firstHit=stats(isolated[k],rate)))
    assert stats(isolated[42],rate)['energy90Ms']<60<stats(isolated[46],rate)['energy90Ms']<300<stats(isolated[49],rate)['energy90Ms']
    (out/'Cymbal-Audit.json').write_text(json.dumps(dict(source=meta['rom_sha256'],sampleRate=rate,
        native=report,played={k:stats(x,rate) for k,x in isolated.items()},hatOverlapFrames=0,events=hits),indent=2)+'\n')
    wavfile.write(out/'Cymbal-Check.wav',rate,np.concatenate([np.r_[isolated[k],np.zeros(round(rate*.32))] for k in (42,46,49)]).astype('f'))
    return output
