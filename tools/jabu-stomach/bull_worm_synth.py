"""MIDI-led electronic arrangement; all 1,385 source onsets/pitches/durations retained."""
from pathlib import Path
from collections import defaultdict,deque
import sys,json,subprocess
import mido,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
P=Path(sys.argv[1]);P.mkdir(exist_ok=True,parents=True);src=Path(sys.argv[2]);sf=Path(sys.argv[3]);score=mido.MidiFile(src);rate=44100;length=3840/48*60/90;frames=round(length*rate);voices=defaultdict(list);playing=defaultdict(deque);cc=defaultdict(lambda:{7:127,11:127,10:64});at=0
for e in score:
 at+=e.time
 if e.type=='control_change':cc[e.channel][e.control]=e.value
 if e.type=='note_on'and e.velocity:playing[(e.channel,e.note)].append((at,e.velocity,cc[e.channel].copy()))
 if e.type=='note_off'or(e.type=='note_on'and not e.velocity):
  a,v,c=playing[(e.channel,e.note)].popleft();voices[e.channel].append((a,at,e.note,v,c))
assert sum(map(len,voices.values()))==1385 and all(not q for q in playing.values())
# Preserve the original score and describe the new sound assignments in the MIDI.
arr=mido.MidiFile(type=1,ticks_per_beat=score.ticks_per_beat);names=['Driven pulse riff','Sustained detuned lead','FM keys','Original DS hat','Filtered synth stabs','Warm synth bed','Digital chime','Sub and saw bass','Original DS drums']
for j,t in enumerate(score.tracks):
 nt=mido.MidiTrack();nt.append(mido.MetaMessage('text',text='Electronic sound design: '+(names[j-1]if j else '90 BPM; original 1385 notes'),time=0));nt.extend(e.copy()for e in t);arr.tracks.append(nt)
# A portable GM MIDI carries the same score and sensible electronic patches.
programs={0:38,1:81,2:4,4:90,5:89,6:98,7:38}
for tr in arr.tracks:
 for e in tr:
  if not hasattr(e,'channel'):continue
  ch=e.channel
  if ch in(3,8):
   e.channel=9
   if e.type in('note_on','note_off'):e.note=42 if ch==3 else {60:36,61:38,62:46}[e.note]
   if e.type=='program_change':e.program=0
   if e.type=='control_change'and e.control in(7,10):e.value=105 if e.control==7 else 64
  elif e.type=='program_change':e.program=programs[ch]
arr.save(P/'Bull-Worm-Synth.mid');stems={};details={}
# Keep the original kit samples, avoiding arbitrary orchestral substitutes.
for ch in(3,8):
 m=mido.MidiFile(type=1,ticks_per_beat=score.ticks_per_beat);m.tracks=[score.tracks[0].copy(),score.tracks[ch+1].copy()];m.save(P/f'drum-{ch}.mid')
 render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py';subprocess.run([sys.executable,str(render),str(P/f'drum-{ch}.mid'),str(sf),str(P/f'drum-{ch}.wav')],check=True,stdout=subprocess.DEVNULL)
 rr,a=wavfile.read(P/f'drum-{ch}.wav');assert rr==rate;stems[ch]=a[:frames].astype(float)/32768

def filt(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a,axis=0)
 if hi:a=sosfilt(butter(2,hi,fs=rate,output='sos'),a,axis=0)
 return a
for ch in(0,1,2,4,5,6,7):
 out=np.zeros((frames,2))
 for start,stop,key,vel,ctrl in voices[ch]:
  onset=round(start*rate);duration=max(1,round((stop-start)*rate));release=round((.045 if ch not in(5,6)else .09)*rate);n=duration+release;t=np.arange(n)/rate;hz=440*2**((key-69)/12);phase=2*np.pi*hz*t
  attack=.007 if ch not in(5,6)else .018
  env=np.minimum(t/attack,1)*(1-np.clip((np.arange(n)-duration)/release,0,1))
  signal=np.zeros((n,2))
  if ch==7:
   wave=.8*np.sin(phase/2)+.32*np.sin(phase)+.10*np.sin(phase*2)+.06*np.sin(phase*3);signal[:]=wave[:,None];env*=.78+.22*np.exp(-t/.09)
  elif ch==6:
   wave=np.sin(phase+.85*np.sin(phase*2.01)*np.exp(-t/.14));signal[:,0]=wave;signal[:,1]=np.sin(phase+.1+.85*np.sin(phase*2.01)*np.exp(-t/.14));env*=np.exp(-t/.24)
  elif ch==2:
   wave=np.sin(phase+1.6*np.sin(2*phase)*np.exp(-t/.09))+.17*np.sin(phase*3);signal[:]=wave[:,None];env*=.3+.7*np.exp(-t/.12)
  else:
   cutoff={0:1600,1:3300,4:2200,5:1500}[ch];sustain={0:.66,1:.83,4:.36,5:.75}[ch];env*=sustain+(1-sustain)*np.exp(-t/.08)
   for channel,cents in enumerate((-5.5,5.5)):
    ph=phase*2**(cents/1200)
    for h in range(1,min(15,int(rate*.43/hz))+1):
     roll=1/np.sqrt(1+(h*hz/(cutoff+1200*np.exp(-t/.055)))**6)
     # Pulse/saw blend gives a sustained electronic body instead of a wind patch.
     pulse=np.sin(.38*np.pi*h)*np.cos(h*ph)/h;saw=((-1)**(h+1))*np.sin(h*ph)/h
     signal[:,channel]+=roll*((.7*pulse+.3*saw)if ch in(0,1)else(.25*pulse+.75*saw))
  amp=(vel/127)**.8*(ctrl.get(7,127)/127)*(ctrl.get(11,127)/127);signal*=env[:,None]*amp
  for k in range(0,n,frames):
   off=(onset+k)%frames;block=signal[k:min(k+frames,n)];first=min(len(block),frames-off);out[off:off+first]+=block[:first]
   if first<len(block):out[:len(block)-first]+=block[first:]
 stems[ch]=filt(out,lo={0:115,1:145,2:170,4:180,5:230,6:350,7:28}[ch],hi=400 if ch==7 else None)
# Set each role against its actual active windows, preserving velocities inside the part.
target={0:.095,1:.165,2:.075,3:.040,4:.070,5:.060,6:.034,7:.125,8:.14};mono=[]
for ch,a in sorted(stems.items()):
 energy=np.sqrt(np.mean(a[:frames//2205*2205].reshape(-1,2205,2)**2,axis=(1,2)));ref=float(np.percentile(energy[energy>energy.max()*.12],75));gain=target[ch]/ref;a*=gain
 details[ch]={'name':names[ch],'notes':len(voices[ch]),'gain':gain,'activeRMS':target[ch]};stems[ch]=a
# Short native-scale ambience, with tails wrapping around the musical loop.
wet=stems[1]+stems[5]+stems[6];amb=np.zeros_like(wet)
for delay,g in[(.047,.07),(.083,.055),(.117,.035),(.157,.022)]:amb+=np.roll(wet,round(rate*delay),axis=0)*g
bass=stems[0]+stems[7];duck=np.ones(frames)
for a,z,key,v,c in voices[8]:
 if key==60:
  idx=(round(a*rate)+np.arange(round(.16*rate)))%frames;duck[idx]=np.minimum(duck[idx],1-.18*np.exp(-np.arange(len(idx))/rate/.055))
mix=sum(a for ch,a in stems.items()if ch not in(0,7))+bass*duck[:,None]+amb
# Mono is the actual in-game arrangement, as with the approved laboratory stream.
mix=mix.mean(1);mix=np.tanh(mix*1.25)/1.25;gain=.77/abs(mix).max();mix*=gain
wavfile.write(P/'Bull-Worm-Synth.wav',rate,mix.astype(np.float32));windows=[float(np.sqrt(np.mean(mix[i:i+rate]**2)))for i in range(0,frames-rate,rate)]
report={'sourceNotes':1385,'addedNotes':0,'scoreTimingPreserved':True,'loopSeconds':length,'roles':details,'finalPeak':float(abs(mix).max()),'RMS':float(np.sqrt(np.mean(mix**2))),'rmsEachSecond':windows,'nativeMethod':'streamed final MIDI arrangement, same method as approved laboratory mix','vaderDeferred':True};(P/'arrangement.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2)[:2500])
