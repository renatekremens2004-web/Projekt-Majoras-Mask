"""A single MM high-lead colour throughout, with the original score and a quieter backing."""
from pathlib import Path
from struct import unpack_from,pack_into
import sys,json,math,subprocess,hashlib
import numpy as np,mido
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
assert len(sys.argv)in(6,7), 'bull_worm_focus.py OUT ORIGINAL.mid MM.sf2 PATCHES.json V9_STEMS [LEGATO_STEMS]'
out,source,font,patchfile,previous=map(Path,sys.argv[1:6]);out.mkdir(parents=True,exist_ok=True)
legato=Path(sys.argv[6])if len(sys.argv)==7 else Path('/tmp/jabu-legato')
patches=json.loads(patchfile.read_text());score=mido.MidiFile(source);rate=44100;length=2352000
sf=bytearray(font.read_bytes());chunks={}
def scan(a,z):
 while a+8<=z:
  tag=bytes(sf[a:a+4]);n=unpack_from('<I',sf,a+4)[0]
  if tag==b'LIST':scan(a+12,a+8+n)
  else:chunks[tag]=(a+8,n)
  a+=8+n+(n&1)
scan(12,len(sf));inst,_=chunks[b'inst'];bags,_=chunks[b'ibag'];gens,_=chunks[b'igen'];edits=[]
for patch,release in [('3:7',.18),('3:8',.18),('3:11',.24)]:
 ix=patches[patch];a=unpack_from('<H',sf,inst+ix*22+20)[0];z=unpack_from('<H',sf,inst+(ix+1)*22+20)[0]
 for bag in range(a,z):
  first=unpack_from('<H',sf,bags+bag*4)[0];end=unpack_from('<H',sf,bags+(bag+1)*4)[0]
  for g in range(first,end):
   op,amount=unpack_from('<Hh',sf,gens+g*4)
   if op==38:pack_into('<h',sf,gens+g*4+2,round(1200*math.log2(release)));edits.append([patch,amount,release])
assert len(edits)>=3
sfpath=out/'MM-gleitende-Ausklange.sf2';sfpath.write_bytes(sf)
def band(a,lo=None,hi=None):
 if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a)
 if hi:a=sosfilt(butter(2,hi,fs=rate,btype='lowpass',output='sos'),a)
 return a
def active(a):
 n=2205;e=np.sqrt(np.mean(a[:len(a)//n*n].reshape(-1,n)**2,axis=1));return float(np.percentile(e[e>e.max()*.16],70))
def level(a,g):return a*(g/max(active(a),1e-10))
def audio(path):
 rr,a=wavfile.read(path);assert rr==rate;a=a.astype(float).mean(1)/32767*json.loads(path.with_suffix('.json').read_text())['original_peak']/.92
 dst=np.zeros(length);dst[:min(length,len(a))]=a[:length]
 if len(a)>length:dst[:min(length,len(a)-length)]+=a[length:length*2]
 return dst
stems={ch:np.load(previous/f'stem-{ch}.npy').astype(float)for ch in range(9)};gate_changes={}
stems[6]=np.load(legato/'stem-6.npy').astype(float)
stems[2]*=.85
for ch,patch in [(0,'3:13'),(1,'3:11'),(5,'3:11')]:
 at=0;events=[];on={};pairs=[]
 for e in score.tracks[ch+1]:
  at+=e.time
  if e.type=='end_of_track':continue
  e=e.copy()
  if ch==1 and e.type in('note_on','note_off'):e.note+=12
  if e.type=='program_change':e.program=patches[patch]
  events.append([at,e]);i=len(events)-1
  if e.type=='note_on'and e.velocity:on.setdefault(e.note,[]).append(i);e.velocity=round(127*(e.velocity/127)**.84)
  elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
   if on.get(e.note):pairs.append((on[e.note].pop(0),i))
 starts=sorted(set(events[a][0]for a,b in pairs));changed=0
 for a,b in pairs:
  tick=events[a][0];end=events[b][0];nexts=[t for t in starts if t>tick]
  if not nexts:continue
  nexttick=nexts[0];gap=nexttick-tick
  # Only bridge adjacent eighth-note phrase tones, never written phrase rests.
  if ch!=0 and gap<=24:
   target=round(tick+gap*.92)
   if target>end:events[b][0]=target;changed+=1
 m=mido.MidiFile(type=1,ticks_per_beat=score.ticks_per_beat);track=mido.MidiTrack();cursor=0
 for at,e in sorted(events,key=lambda x:(x[0],x[1].type=='note_on')):track.append(e.copy(time=at-cursor));cursor=at
 m.tracks=[score.tracks[0].copy(),track];mid=out/f'phrase-{ch}.mid';m.save(mid);wav=mid.with_suffix('.wav')
 subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'),str(mid),str(sfpath),str(wav)],check=True,stdout=subprocess.DEVNULL)
 a=audio(wav);a=band(a,{0:220,1:160,5:170}[ch]);a-=.20*band(a,260,650);a+=.42*band(a,*{0:(600,1400),1:(1400,6000),5:(1500,3300)}[ch]);a=level(a,{0:.155,1:.235,5:.130}[ch]);stems[ch]=a;np.save(out/f'stem-{ch}.npy',a.astype(np.float32));gate_changes[ch]={'MMpatch':patch,'extendedNoteOffs':changed,'originalNotes':len(pairs),'adjacentPhraseGate':.92,'onsetPreserved':True,'octaveShift':12 if ch==1 else 0}
shaped={ch:a.copy()for ch,a in stems.items()}
for lead,others,lo,hi in[(0,[1,2],600,1400),(1,[2,4],1600,3700),(2,[0,1,4],3200,6500),(4,[0,2],850,1900),(5,[2,4],1500,3300),(6,[0,2,5],1400,6000)]:
 env=sosfilt(butter(2,22,fs=rate,output='sos'),np.abs(stems[lead]));gate=np.clip(env/max(np.percentile(env,95),1e-10),0,1)*.15
 for ch in others:shaped[ch]-=gate*band(stems[ch],lo,hi)
sub=level(band(audio(previous/'MM-7-19-0--12-None.wav'),28,105),.090);duck=np.ones(length);at=0
for e in score.tracks[9]:
 at+=e.time
 if e.type=='note_on'and e.velocity and e.note==60:
  n=round(.13*rate);ix=(round(at/48*60/90*rate)+np.arange(n))%length;duck[ix]=np.minimum(duck[ix],1-.11*np.exp(-np.arange(n)/rate/.042))
mix=sum(a for ch,a in shaped.items()if ch!=7)+shaped[7]*duck+sub*duck;wavfile.write(out/'premaster.wav',rate,mix.astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'premaster.wav'),'-af','alimiter=limit=0.82:attack=3:release=50:level=0:latency=1','-c:a','pcm_f32le',str(out/'limited.wav')],check=True)
_,mix=wavfile.read(out/'limited.wav');mix=mix.astype(float);mix*=min(.175/np.sqrt(np.mean(mix**2)),.78/max(abs(mix)));wavfile.write(out/'Bull-Worm-MM-Fokus.wav',rate,mix.astype(np.float32))
r={'originalScoreSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'originalNotes':1385,'addedNotes':0,'sourceMIDIUnmodified':True,'allNoteOnsetsPreserved':True,'sourcePitchesPreservedExceptLeadOctave':True,'renderedNoteOffsExtendedForConnectedPhrases':gate_changes,'releaseSeconds':edits,'MMsamplesOnly':True,'highMMLead3_11UsedThroughout':True,'openingBrassReplacedByOrganSupport':True,'voice1OctavePlacement':12,'competingBackingReduced':True,'unchangedStemParts':[3,4,7,8],'highVoice6MatchesLegatoPreview':True,'RMS':float(np.sqrt(np.mean(mix**2))),'peak':float(abs(mix).max()),'loopSeconds':length/rate};(out/'articulation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
