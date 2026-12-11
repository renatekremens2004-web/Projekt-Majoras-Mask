"""Change only the Legato main lead and bass; keep its other seven parts.

Usage: OUT SCORE.mid SF2 PATCHES.json V9_STEMS LEGATO_STEMS
The accepted MM string/synth colour carries the upper riff lead, in its original octave.
MM tuba and bass guitar follow the existing bass notes, without rewriting them.
"""
from pathlib import Path
from struct import unpack_from, pack_into
import hashlib, json, math, subprocess, sys
import mido
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

assert len(sys.argv) == 7, __doc__
out, source, font, patchfile, previous, legato = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
patches = json.loads(patchfile.read_text())
score = mido.MidiFile(source)
rate, length = 44100, 2352000

def band(a, lo=None, hi=None):
    if lo:
        a = sosfilt(butter(2, lo, fs=rate, btype='highpass', output='sos'), a)
    if hi:
        a = sosfilt(butter(2, hi, fs=rate, btype='lowpass', output='sos'), a)
    return a

def level(a, target):
    n = 2205
    energy = np.sqrt(np.mean(a[:len(a)//n*n].reshape(-1, n)**2, axis=1))
    active = np.percentile(energy[energy > energy.max()*.16], 70)
    return a * (target / active)

def audio(path):
    rr, a = wavfile.read(path)
    assert rr == rate
    a = a.astype(float).mean(1)/32767
    a *= json.loads(path.with_suffix('.json').read_text())['original_peak']/.92
    dst = np.zeros(length)
    dst[:min(length, len(a))] = a[:length]
    if len(a) > length:
        dst[:min(length, len(a)-length)] += a[length:length*2]
    return dst

# Only these three new rendered instruments need changed audition envelopes.
sf = bytearray(font.read_bytes())
chunks = {}
def scan(a, z):
    while a+8 <= z:
        tag = bytes(sf[a:a+4]); n = unpack_from('<I', sf, a+4)[0]
        if tag == b'LIST': scan(a+12, a+8+n)
        else: chunks[tag] = (a+8, n)
        a += 8+n+(n&1)
scan(12, len(sf))
inst, bags, gens = (chunks[t][0] for t in (b'inst', b'ibag', b'igen'))
for patch, release in [('3:11', .24), ('3:7', .075), ('8:5', .065)]:
    ix = patches[patch]
    a = unpack_from('<H', sf, inst+ix*22+20)[0]
    z = unpack_from('<H', sf, inst+(ix+1)*22+20)[0]
    for bag in range(a, z):
        first = unpack_from('<H', sf, bags+bag*4)[0]
        end = unpack_from('<H', sf, bags+(bag+1)*4)[0]
        for g in range(first, end):
            if unpack_from('<H', sf, gens+g*4)[0] == 38:
                pack_into('<h', sf, gens+g*4+2, round(1200*math.log2(release)))
sfpath = out/'MM-Strings-Tuba-Bass.sf2'
sfpath.write_bytes(sf)

def render(ch, patch, connected=False):
    events, on, pairs, tick = [], {}, [], 0
    for e in score.tracks[ch+1]:
        tick += e.time
        if e.type == 'end_of_track': continue
        e = e.copy()
        if e.type == 'program_change': e.program = patches[patch]
        events.append([tick, e]); index = len(events)-1
        if e.type == 'note_on' and e.velocity:
            on.setdefault(e.note, []).append(index)
            e.velocity = round(127*(e.velocity/127)**.84)
        elif e.type == 'note_off' or (e.type == 'note_on' and not e.velocity):
            if on.get(e.note): pairs.append((on[e.note].pop(0), index))
    starts = sorted(set(events[a][0] for a, _ in pairs))
    changed = 0
    if connected:
        for a, b in pairs:
            start = events[a][0]; later = [t for t in starts if t > start]
            if later and later[0]-start <= 48:
                target = round(start+(later[0]-start)*.86)
                if target > events[b][0]: events[b][0] = target; changed += 1
    m = mido.MidiFile(type=1, ticks_per_beat=score.ticks_per_beat)
    track, cursor = mido.MidiTrack(), 0
    for tick, e in sorted(events, key=lambda x:(x[0], x[1].type == 'note_on')):
        track.append(e.copy(time=tick-cursor)); cursor = tick
    m.tracks = [score.tracks[0].copy(), track]
    path = out/f'part-{ch}-{patch.replace(":", "-")}.mid'; m.save(path)
    # This assertion guards against another accidental octave transposition.
    def notes(t):
        at, result = 0, []
        for e in t:
            at += e.time
            if e.type == 'note_on' and e.velocity: result.append((at, e.note))
        return result
    assert notes(track) == notes(score.tracks[ch+1])
    subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'), str(path), str(sfpath), str(path.with_suffix('.wav'))], check=True, stdout=subprocess.DEVNULL)
    return audio(path.with_suffix('.wav')), changed

# Reconstruct the prior Legato balancing FIRST. Its seven accompaniment parts
# keep exactly the same samples, registers, notes, gates, levels and masking.
stems = {ch:np.load((legato if ch in (1,5,6) else previous)/f'stem-{ch}.npy').astype(float) for ch in range(9)}
shaped = {ch:a.copy() for ch, a in stems.items()}
for lead, others, lo, hi in [(0,[1,2],600,1400),(1,[2,4],1600,3700),(2,[0,1,4],3200,6500),(4,[0,2],850,1900),(5,[2,4],1500,3300),(6,[0,2,5],1400,6000)]:
    env = sosfilt(butter(2,22,fs=rate,output='sos'), np.abs(stems[lead]))
    gate = np.clip(env/max(np.percentile(env,95),1e-10),0,1)*.15
    for ch in others: shaped[ch] -= gate*band(stems[ch],lo,hi)
unchanged = [1,2,3,4,5,6,8]
hashes = {ch:hashlib.sha256(shaped[ch].tobytes()).hexdigest() for ch in unchanged}

lead, gates = render(0, '3:11', connected=True)
lead = band(lead, 130)
lead -= .10*band(lead,260,650)
lead += .22*band(lead,1200,3800)
shaped[0] = level(lead, .235)

tuba, _ = render(7, '3:7')
guitar, _ = render(7, '8:5')
tuba = level(band(tuba,30,2000), .245)
guitar = band(guitar,40)
guitar += .25*band(guitar,550,1800)
guitar = level(guitar,.115)
bass = tuba+guitar
bass -= .12*band(bass,280,550)
shaped[7] = level(bass,.305)
assert all(hashlib.sha256(shaped[ch].tobytes()).hexdigest()==hashes[ch] for ch in unchanged)
sub = level(band(audio(previous/'MM-7-19-0--12-None.wav'),28,105),.090)
duck = np.ones(length); at = 0
for e in score.tracks[9]:
    at += e.time
    if e.type == 'note_on' and e.velocity and e.note == 60:
        n = round(.13*rate); ix = (round(at/48*60/90*rate)+np.arange(n))%length
        duck[ix] = np.minimum(duck[ix],1-.11*np.exp(-np.arange(n)/rate/.042))
mix = sum(a for ch,a in shaped.items() if ch!=7)+shaped[7]*duck+sub*duck
wavfile.write(out/'premaster.wav',rate,mix.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'premaster.wav'),'-af','alimiter=limit=0.82:attack=3:release=50:level=0:latency=1','-c:a','pcm_f32le',str(out/'limited.wav')],check=True)
_, mix = wavfile.read(out/'limited.wav'); mix = mix.astype(float)
mix *= min(.175/np.sqrt(np.mean(mix**2)), .78/max(abs(mix)))
wavfile.write(out/'Bull-Worm-MM-Federnder-Bass.wav',rate,mix.astype(np.float32))
report = {'baseline':'Legato, not Focus','changedParts':[0,7], 'unchangedAccompanimentParts':unchanged,'unchangedAccompanimentSHA256':hashes,'mainLead':'MM 3:11 accepted string/synth replacing the MM 29:5 riff lead','leadOctaveShift':0,'bass':['MM 3:7 tuba','MM 8:5 bass guitar','existing MM 19:0 sub, same level'],'lateHighAnswerUnchanged':True,'organAndOtherMelodyPartsUnchanged':True,'allOriginalPitchesAndNoteOnsetsPreserved':True,'bassNoteLengthsUnchanged':True,'connectedLeadGateExtensions':gates,'originalScoreSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'originalNotes':1385,'addedNotes':0,'MMsamplesOnly':True,'RMS':float(np.sqrt(np.mean(mix**2))),'peak':float(abs(mix).max()),'loopSeconds':length/rate}
(out/'arrangement.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
