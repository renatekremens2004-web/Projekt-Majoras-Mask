"""Refine the accepted Synthlead/Federbass audition: intro only, bass detail.
Arguments match bull_worm_bounce.py: OUT SCORE SF2 PATCHES V9_STEMS LEGATO_STEMS.
"""
from pathlib import Path
import hashlib, json, runpy, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

assert len(sys.argv) == 7, __doc__
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
script = Path(__file__).with_name('bull_worm_bounce.py')
sys.argv = [str(script), str(out/'baseline'), *sys.argv[2:]]
# Reproduce the accepted arrangement first; the previous published MP3 stays intact.
ns = runpy.run_path(str(script))
rate, length = ns['rate'], ns['length']
band, level, render = ns['band'], ns['level'], ns['render']
stems, shaped = ns['stems'], ns['shaped']
unchanged = [0,2,3,4,5,6,8]
hashes = {ch:hashlib.sha256(shaped[ch].tobytes()).hexdigest() for ch in unchanged}

# The still-present tuba is voice 1. Replace it ONLY during the introduction
# with the already accepted MM 3:11 colour, in the same original register.
intro, _ = render(1, '3:11', connected=True)
intro = band(intro, 160)
intro -= .20*band(intro,260,650)
intro += .42*band(intro,1600,3700)
intro = level(intro,.235)
dry = intro.copy()
for lead, lo, hi in [(0,600,1400),(2,3200,6500)]:
    env = sosfilt(butter(2,22,fs=rate,output='sos'),np.abs(stems[lead]))
    gate = np.clip(env/max(np.percentile(env,95),1e-10),0,1)*.15
    intro -= gate*band(dry,lo,hi)
old_lead = shaped[1].copy()
start, end = round(8.95*rate), round((28/3)*rate)
blend = np.ones(length); blend[end:] = 0
blend[start:end] = .5+.5*np.cos(np.linspace(0,np.pi,end-start))
shaped[1] = blend*intro+(1-blend)*old_lead
assert np.array_equal(shaped[1][end:],old_lead[end:])

# More string attack and a little deeper fundamental, following the SAME bass
# onsets. No extra bass notes, no new oscillator and no change to drum timing.
transient = np.ones(length); tick = 0
for e in ns['score'].tracks[8]:
    tick += e.time
    if e.type == 'note_on' and e.velocity:
        n = round(.09*rate); ix = (round(tick/48*60/90*rate)+np.arange(n))%length
        transient[ix] = np.maximum(transient[ix],1+.30*np.exp(-np.arange(n)/rate/.025))
bass = ns['tuba']+ns['guitar']*1.22*transient
bass -= .12*band(bass,280,550)
shaped[7] = level(bass,.320)
sub = ns['sub']*(.105/.090)
assert all(hashlib.sha256(shaped[ch].tobytes()).hexdigest()==hashes[ch] for ch in unchanged)
mix = sum(a for ch,a in shaped.items() if ch!=7)+(shaped[7]+sub)*ns['duck']
wavfile.write(out/'premaster.wav',rate,mix.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'premaster.wav'),'-af','alimiter=limit=0.82:attack=3:release=50:level=0:latency=1','-c:a','pcm_f32le',str(out/'limited.wav')],check=True)
_, mix = wavfile.read(out/'limited.wav'); mix = mix.astype(float)
mix *= min(.175/np.sqrt(np.mean(mix**2)),.78/max(abs(mix)))
wavfile.write(out/'Bull-Worm-MM-Intro-Bass.wav',rate,mix.astype(np.float32))
report = ns['report'] | {'baseline':'accepted Synthlead/Federbass c51e638',
    'changedPartsComparedWithAccepted':[1,7],'changedParts':[1,7],
    'bass':['MM 3:7 tuba','MM 8:5 bass guitar with stronger attack','existing MM 19:0 sub lifted from .090 to .105'],
    'organAndOtherMelodyPartsUnchanged':False,'organAndSevenBackingPartsUnchanged':True,
    'introInstrument':'existing MM 3:11 string/synth replaces only voice 1 before 9.333 s',
    'originalTubaReturnsAtSeconds':end/rate,'introCrossfadeStartsAtSeconds':start/rate,
    'tubaAfterIntroUnchangedBeforeMastering':True,
    'unchangedAccompanimentParts':unchanged,'unchangedAccompanimentSHA256':hashes,
    'bassBodyActiveRMS':.320,'previousBassBodyActiveRMS':.305,
    'bassGuitarAttackGain':1.22,'bassTransientBoost':.30,
    'subActiveRMS':.105,'previousSubActiveRMS':.090,
    'RMS':float(np.sqrt(np.mean(mix**2))),'peak':float(abs(mix).max())}
(out/'arrangement.json').write_text(json.dumps(report,indent=2))
print('Intro/bass revision ready; original tuba unchanged after',end/rate,'s')
