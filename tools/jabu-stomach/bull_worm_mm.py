"""Transfer the nine original DS parts to decoded MM sample instruments.
No notes are composed, omitted, shortened or quantised. Reference DS stems
establish balance and phrase handoffs, rather than a single loud lead patch.
"""
from pathlib import Path
import sys,json,subprocess,hashlib
import numpy as np,mido
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
P,source,dsfont,mmfont,patches=map(Path,sys.argv[1:]);P.mkdir(parents=True,exist_ok=True)
patches=json.loads(patches.read_text());score=mido.MidiFile(source);rate=44100;length=round(80/90*60*rate)
render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'
# Original Zora Hall keyboard/bass timbres, native harpsichord and mallet.
roles={0:('11:1','Upper bass riff'),1:('11:2','Articulated main synth/guitar'),2:('11:0','Foreground keys and answers'),4:('3:13','Harpsichord rhythmic stabs'),5:('11:2','Main line handoff, bars 13-20'),6:('3:15','Upper answer, bars 17-20'),7:('19:0','Bass foundation')}
def stem(ch,kind):
 path=P/f'{kind}-{ch}.wav'
 if not path.exists():
  m=mido.MidiFile(type=1,ticks_per_beat=score.ticks_per_beat);m.tracks=[score.tracks[0].copy(),score.tracks[ch+1].copy()]
  if kind=='mm':
   for e in m.tracks[1]:
    if e.type=='program_change':e.program=patches[roles[ch][0]]
  mid=path.with_suffix('.mid');m.save(mid)
  subprocess.run([sys.executable,str(render),str(mid),str(mmfont if kind=='mm'else dsfont),str(path)],check=True,stdout=subprocess.DEVNULL)
 rr,a=wavfile.read(path);assert rr==rate
 # Undo renderer audition normalization so the DS reference remains meaningful.
 a=a.astype(np.float64).mean(1)/32767*json.loads(path.with_suffix('.json').read_text())['original_peak']/.92
 out=np.zeros(length);out[:min(length,len(a))]=a[:length]
 if len(a)>length:out[:min(length,len(a)-length)]+=a[length:length*2]
 return out
refs={ch:stem(ch,'ds')for ch in range(9)};mixes={};report={};bar=round(192/48*60/90*rate)
# Preserve DS's relative voice balance. Small intentional accents remain explicit.
accent={0:1.04,1:1.10,2:1.10,3:.82,4:1.0,5:1.12,6:1.12,7:1.15,8:1.04}
for ch in range(9):
 a=stem(ch,'mm')if ch in roles else refs[ch].copy();ref=refs[ch]
 # Compare phrase energy, not whole-loop RMS (later voices contain long rests).
 times=[];gains=[];bars=[]
 for start in range(0,length,bar):
  end=min(start+bar,length);rr=float(np.sqrt(np.mean(ref[start:end]**2)));mr=float(np.sqrt(np.mean(a[start:end]**2)))
  if rr>1e-5 and mr>1e-7:times.append((start+end)/2);gains.append(rr/mr);bars.append((start//bar,rr,mr))
 base=float(np.median(gains));gain=np.interp(np.arange(length),times,np.clip(gains,base*.65,base*1.6))*accent[ch]
 a*=gain
 # Leave fundamentals intact; clean only DC/very low rumble.
 a=sosfilt(butter(2,26 if ch==7 else 42,fs=rate,btype='highpass',output='sos'),a)
 mixes[ch]=a;report[ch]={'MMpatch':roles[ch][0]if ch in roles else 'original DS kit','role':roles[ch][1]if ch in roles else 'Original percussion','baseReferenceGain':base,'referenceAccent':accent[ch],'activeBars':[b[0]+1 for b in bars]}
 np.save(P/f'final-stem-{ch}.npy',a.astype(np.float32))
# A short shared room, keeping fast counterlines dry and intelligible.
wet=mixes[1]+mixes[5]+mixes[6];amb=sum(np.roll(wet,round(rate*t))*g for t,g in[(.043,.045),(.073,.03),(.119,.018)])
mix=sum(mixes.values())+amb
# Gentle glue; no per-section loudness replacement and no synthetic added bass notes.
pre=float(abs(mix).max());mix=np.tanh(mix/max(pre,1e-6)*1.12);mix*=.78/abs(mix).max()
wavfile.write(P/'Bull-Worm-MM.wav',rate,mix.astype(np.float32))
# Keep a fully faithful score, with track annotations; exact original events unchanged.
original=[(j,e.time,e.type,getattr(e,'note',None),getattr(e,'velocity',None))for j,t in enumerate(score.tracks)for e in t if e.type in('note_on','note_off')]
for j,t in enumerate(score.tracks):
 if j and j-1 in roles:t.insert(0,mido.MetaMessage('text',text='MM '+roles[j-1][0]+'; '+roles[j-1][1]))
score.save(P/'Bull-Worm-Original-mit-MM-Stimmenplan.mid');check=mido.MidiFile(P/'Bull-Worm-Original-mit-MM-Stimmenplan.mid');assert original==[(j,e.time,e.type,getattr(e,'note',None),getattr(e,'velocity',None))for j,t in enumerate(check.tracks)for e in t if e.type in('note_on','note_off')]
result={'sourceNotes':sum(e.type=='note_on'and e.velocity>0 for t in score.tracks for e in t),'addedNotes':0,'allNoteEventsAndTimingIdentical':True,'balanceReference':'Original DS MIDI and SBNK/SWAR rendered separately, phrase-energy matched','sourceSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'roles':report,'loopSeconds':length/rate,'peak':float(abs(mix).max()),'RMS':float(np.sqrt(np.mean(mix**2))),'RMSperSecond':[float(np.sqrt(np.mean(mix[i:i+rate]**2)))for i in range(0,length,rate)]};(P/'arrangement.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2)[:2500])
