"""Translate Space Action from its measured DS roles to original MM PCM.

SOURCE.mid MM_DECODED_DIR PHRASE_EVENTS.json OUT_DIR [NATIVE_LIFETIMES.json]
No DS audio is mixed: the optional phrase transcription contains events only.
"""
from pathlib import Path
import sys,json,hashlib,math,subprocess,argparse
import numpy as np,mido
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
R=44100;SPT=495868/48/1e6;T=3072*SPT;N=round(T*R)
ap=argparse.ArgumentParser(description=__doc__)
for name in ('source','decoded','phrase','output'):ap.add_argument(name,type=Path)
ap.add_argument('lifetimes',type=Path,nargs='?');ap.add_argument('--balance',action='store_true');ap.add_argument('--punch',action='store_true');ap.add_argument('--clarity',action='store_true')
args=ap.parse_args();CLARITY=args.clarity;PUNCH=args.punch or CLARITY;BALANCE=args.balance or PUNCH
src,decoded,phrasepath,out=args.source,args.decoded,args.phrase,args.output;out.mkdir(parents=True,exist_ok=True)
inst={f'{i["font"]}:{i["program"]}':i for i in json.loads((decoded/'instruments.json').read_text())};samples=json.loads((decoded/'samples.json').read_text());pcm={}
inst['3:15-low']=dict(inst['3:15'],regions=[dict(inst['3:15']['regions'][0],range=[0,127])])
score=mido.MidiFile(src);notes={};controls={};count=0
for ch,tr in enumerate(score.tracks[1:]):
 at=0;pending={};rows=[];cc={}
 for e in tr:
  at+=e.time
  if e.type=='control_change':cc[e.control]=e.value
  if e.type=='note_on'and e.velocity:pending.setdefault(e.note,[]).append((at,e.velocity))
  elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
   tick,vel=pending[e.note].pop(0);rows.append(dict(tick=tick,end=at,pitch=e.note,velocity=vel));count+=1
 assert not any(pending.values());notes[ch]=sorted(rows,key=lambda a:a['tick']);controls[ch]=cc
assert count==450
lifetimes=json.loads(args.lifetimes.read_text()) if args.lifetimes else None
if lifetimes:
 for ch,rows in notes.items():
  for n in rows:
   candidates=[q for q in lifetimes['notes']if q['track']==ch and q['pitch']==n['pitch']]
   if candidates:
    q=min(candidates,key=lambda q:abs(q['start']-lifetimes['initial_note_start']-n['tick']*SPT))
    if abs(q['start']-lifetimes['initial_note_start']-n['tick']*SPT)<.065:n['nativeDuration']=q['duration']

def filt(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=R,btype='highpass',output='sos'),a,axis=0)
 if hi:a=sosfilt(butter(2,hi,fs=R,btype='lowpass',output='sos'),a,axis=0)
 return a

def peq(a,hz,db,q=.75):
 # RBJ peaking EQ: articulation changes only, preserving the existing samples.
 from scipy.signal import lfilter
 A=10**(db/40);w=2*np.pi*hz/R;alpha=np.sin(w)/(2*q);c=np.cos(w)
 b=np.array([1+alpha*A,-2*c,1-alpha*A]);d=np.array([1+alpha/A,-2*c,1-alpha/A])
 return lfilter(b/d[0],d/d[0],a,axis=0)

def sample(patch,pitch,seconds,vibrato=None,skip=0):
 reg=next(a for a in inst[patch]['regions']if a['range'][0]<=pitch<=a['range'][1]);sid=reg['sample'];meta=samples[sid]
 if sid not in pcm:pcm[sid]=np.load(decoded/(str(sid)+'.npy')).astype(float)/32768
 x=pcm[sid];n=round(seconds*R);t=np.arange(n)/R;ratio=32000/R*reg['tuning']*2**((pitch-60)/12)
 if vibrato:
  cents,hz=vibrato;phase=skip+np.cumsum(ratio*2**(cents*np.sin(2*np.pi*hz*t)/1200))
 else:phase=skip+np.arange(n)*ratio
 if meta['looped']:
  ls,le=meta['loop_start'],meta['loop_end'];phase=np.where(phase>=le,ls+np.remainder(phase-ls,le-ls),phase)
 return np.interp(phase,np.arange(len(x)),x,left=0,right=0)

def voice(ch,patch,attack=.003,release20=.5,decay=None,vibrato=None,cap=8,transpose=0,oneshot=False,tremolo=None,bassColor=False):
 rows=notes[ch];a=np.zeros(N*3+R*12);allrows=[]
 for repeat in range(3):
  for n in rows:allrows.append(dict(n,tick=n['tick']+repeat*3072,end=n['end']+repeat*3072))
 for ix,n in enumerate(allrows):
  start=round(n['tick']*SPT*R);gate=(n['end']-n['tick'])*SPT;dur=gate+release20*3.5
  if cap and ix+cap<len(allrows):dur=min(dur,(allrows[ix+cap]['tick']-n['tick'])*SPT)
  if n.get('nativeDuration')and ch in(1,3,4,5):dur=min(dur,n['nativeDuration'])
  if dur<=0:continue
  x=sample(patch,n['pitch']+transpose,dur,vibrato,skip=800 if bassColor else 0);t=np.arange(len(x))/R
  env=np.minimum(t/max(attack,1/R),1.)*np.exp(-math.log(10)*np.maximum(0,t-gate)/max(release20,1e-4))
  if decay:env*=np.exp(-t/decay)
  if bassColor:
   # DS bass waveform drops about 10 dB after its initial 20 ms at root59,
   # with a quiet loop body. Keep that punch instead of sustaining its overtone.
   env*=.12+.88*np.exp(-t/.012)
  if oneshot:env=np.minimum(t/.002,1)*np.exp(-t/max(decay or .2,1e-3))
  if attack==.62:env*=10**(np.interp(t,[0,.0313,.0886,.1875,.2917,.4636,.5678,.62],[-72.3,-60,-40,-20,-10,-3,-1,0])/20)/np.maximum(np.minimum(t/.62,1),1e-8)
  if tremolo:env*=10**(tremolo[0]*np.sin(2*np.pi*tremolo[1]*t)/20)
  x*=env*(n['velocity']/127)**1.5
  fade=min(220,len(x));x[-fade:]*=np.linspace(1,0,fade)
  z=min(len(x),len(a)-start)
  if z>0:a[start:start+z]+=x[:z]
 return a[N:N*2].copy()

def stereo(a,pan=0,hz=0,depth=0):
 t=np.arange(len(a))/R;p=pan+depth*np.sin(2*np.pi*hz*t)
 return np.column_stack((a*np.sqrt((1-p)/2),a*np.sqrt((1+p)/2)))

def rms(a):return float(np.sqrt(np.mean(a*a)))
def gain(a,target):return a*target/max(rms(a),1e-9)
def activity(rows,gated=False,delay=0):
 a=np.zeros(N)
 for note in rows:
  k=round(note['tick']*SPT*R);gate=(note['end']-note['tick'])*SPT if gated else .05
  n=min(round((gate+.25+delay)*R),N-k);t0=np.arange(n)/R-delay
  e=np.minimum(np.maximum(t0,0)/.008,1)*np.exp(-np.maximum(t0-gate,0)/(.11 if gated else .045))
  a[k:k+n]=np.maximum(a[k:k+n],e)
 return a
# Timbres chosen from actual native samples at the written registers.
parts={}
comp=gain(filt(voice(1,'3:15-low',release20=2.84,cap=8),150,10500),.055)
if BALANCE:
 comp=peq(comp,2400,4)
 # The motif becomes accompaniment when the written wobbling answer enters.
 comp*=10**(-2.2*activity(notes[3],gated=True)/20)
if CLARITY:
 # The same MM bell program's actual upper register supplies the attack; the
 # long lower-region body and its original note gates remain intact.
 bell_attack=filt(voice(1,'3:15',attack=.002,release20=.13,decay=.10,cap=8),1700,6000)
 comp+=gain(bell_attack,.011)*10**(-1.5*activity(notes[3],gated=True)/20)
parts[1]=stereo(comp,-.1)
bass=filt(voice(2,'3:15-low',release20=.771,decay=.34,cap=4,transpose=24,bassColor=BALANCE),250,1600)
body=filt(voice(2,'8:5',release20=.26,decay=.20,cap=3),45,380)
bass=gain(bass,.079)
if BALANCE:bass+=(peq(bass,700,-1.6)-bass)*activity(notes[4],delay=.04)
bass+=gain(body,.045 if PUNCH else .020 if BALANCE else .014)
if PUNCH:
 # Existing MM bass timbre follows the written riff one octave lower, quietly.
 sub=filt(voice(2,'8:5',release20=.19,decay=.18,cap=3,transpose=-12),35,110)
 bass+=gain(sub,.020)
parts[2]=stereo(filt(bass,35),0,5.62465,22/127)
answer=gain(filt(voice(3,'29:0',attack=.026,release20=.834,vibrato=(76.6,4.12474),cap=4),100,7000),.078)
if BALANCE:answer=peq(answer,2100,-2)
parts[3]=stereo(answer,.08)
accent=voice(4,'3:15',release20=.682,decay=.4,cap=4)
accent_gain=.031/max(rms(accent),1e-9)
parts[4]=stereo(accent*accent_gain,-.04,2.24986,16/127)
# A slow swelling color, not a pluck. A quiet brass body follows the DS tremolo.
pad=voice(5,'29:5',attack=.62,release20=6.3556,cap=6,tremolo=(4.3,8.24949))
t=np.arange(N)/R
parts[5]=stereo(gain(filt(pad,480,4800),.018),.18)
# Match the written kick/snare attacks. Use complete native one-shots.
keep=notes[6];drum=np.zeros(N)
for key,patch,target in [(60,'32:138',.045),(61,'32:148',.038)]:
 notes[6]=[dict(n,pitch=60)for n in keep if n['pitch']==key]
 hit=gain(voice(6,patch,release20=.4,cap=0,oneshot=True,decay=.16,transpose=14 if key==60 else 0),target)
 if BALANCE and key==61:hit=peq(hit,320,4)*10**(1/20)
 drum+=hit
notes[6]=keep
parts[6]=stereo(drum)
parts[7]=stereo(gain(voice(7,'3:15',release20=.682,decay=.4,cap=6),.0072*10**((2.5 if BALANCE else 0)/20)),.34)
# Phrase0 is reconstructed from measured source note/transient events with MM
# guitar/organ PCM. The original waveform is not read or copied into the mix.
phrase=json.loads(phrasepath.read_text())
original=notes[0];notes[0]=[]
for base in original:
 for e in phrase['events']:
  notes[0].append(dict(tick=base['tick']+e['time']/SPT,end=base['tick']+(e['time']+e['duration'])/SPT,pitch=e['pitch'],velocity=round(e['velocity'])))
wah=voice(0,phrase.get('patch','19:1'),release20=.09,decay=None,cap=8)
bright=voice(0,phrase.get('patch','19:1'),release20=.09,decay=None,cap=8,transpose=12)
wah+=.35*filt(bright,550,5000)
if CLARITY:
 # A quiet upper harmonic of the existing guitar sample restores the bright
 # attacks of the measured wah phrase without increasing its low buzz.
 detail=filt(voice(0,phrase.get('patch','19:1'),release20=.07,decay=.105,cap=8,transpose=24),850,4200)
# Swept resonant color is rendered with a filter bank, driven by measured phrase
# energy/brightness points; sample source stays entirely MM.
from scipy.signal import iirpeak,lfilter
wah=filt(wah,120,5000)
points=phrase.get('brightness',[])
if points:
 phase=np.remainder(t,T/16);times=np.array([p[0]for p in points]);freq=np.interp(phase,times,[p[1]for p in points]);frequencies=np.geomspace(350,2400,12);filtered=[]
 for f in frequencies:
  b,a=iirpeak(f,1.8,fs=R);filtered.append(lfilter(b,a,wah))
 stack=np.array(filtered);idx=np.interp(np.log(freq),np.log(frequencies),np.arange(len(frequencies)));low=np.floor(idx).astype(int);high=np.minimum(low+1,len(frequencies)-1);frac=idx-low;wah=.38*wah+2.8*(stack[low,np.arange(N)]*(1-frac)+stack[high,np.arange(N)]*frac)
wah=gain(wah,.095)
if BALANCE:
 # Preserve the funky phrase body; open a little space only for snare hits.
 wah+=(peq(wah,350,-2)-wah)*activity([n for n in notes[6]if n['pitch']==61])
if CLARITY:wah+=gain(detail,.013)
parts[0]=stereo(wah,-.06)
notes[0]=original
if PUNCH:
 parts[0]*=10**(-4/20)
 parts[5]*=10**(-2/20)
 # Phrase contrast grows with the written handoffs, then returns into the loop.
 phrase_db=np.interp(np.arange(N)/R,[0,7.8,8.4,15.7,16.3,23.6,24.2,29.7,T],[-.6,-.6,.3,.3,.8,.8,1.3,1.3,-.6])
 for ch in (4,7):parts[ch]*=10**(phrase_db[:,None]/20)
mix=sum(parts.values());# short common room, preserving rhythm and clarity
wet=np.zeros_like(mix)
for delay,g in[(.037,.055),(.071,.032),(.113,.018)]:wet+=np.roll(mix[:,::-1],round(delay*R),axis=0)*g
mix+=wet
master=min(.135/rms(mix),.86/np.max(np.abs(mix)));mix*=master
for ch,a in parts.items():wavfile.write(out/f'stem-{ch}.wav',R,(a*master).astype(np.float32))
wavfile.write(out/'Patrick-MM-Loop.wav',R,mix.astype(np.float32));wavfile.write(out/'Patrick-MM-Preview.wav',R,np.r_[mix,mix].astype(np.float32))
report=dict(revision=6 if CLARITY else 5 if PUNCH else 4 if BALANCE else 3,originalNotes=count,sourceMidiSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),MMOnly=True,DSAudioImported=False,secondsPerLoop=T,peak=float(abs(mix).max()),RMS=rms(mix),masterGain=master,parts={str(ch):dict(RMS=rms(a),peak=float(abs(a).max()))for ch,a in parts.items()},notes=notes,phrase=phrase)
(out/'arrangement.json').write_text(json.dumps(report,indent=2)+'\n');print({k:v for k,v in report.items()if k not in('notes','phrase')})

subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'Patrick-MM-Preview.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'Patrick-MM.mp3')],check=True)
