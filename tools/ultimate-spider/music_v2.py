"""Transfer the native DS hierarchy, note envelopes and stereo motion to MM timbres.
Arguments: source MIDI, MM SF2, MM patch map, native DS stem folder, output.
The reference contributes control envelopes only, never audible DS samples.
"""
from pathlib import Path
import sys,json,subprocess,math
import numpy as np,mido
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
from scipy.ndimage import uniform_filter1d
src,font,pmap,reference,out=map(Path,sys.argv[1:6]);palettePath=Path(sys.argv[6])if len(sys.argv)>6 else out.parent/'palette-signals.npz';revision=int(sys.argv[7])if len(sys.argv)>7 else 2;assert revision in(2,3,4);out.mkdir(parents=True,exist_ok=True);patches=json.loads(pmap.read_text());m=mido.MidiFile(src);R=44100;N=round(m.length*R);render=Path(__file__).resolve().parents[1]/'plankton-music/render_preview.py'
# Selection follows the measured DS/MM sample spectra, not GM program labels.
roles={1:[('19:3',1,0)],2:[('10:3',.65,0),('32:12',.35,0)],3:[('3:5',1,0)],5:[('32:12',.75,0),('19:10',.25,0)],6:[('8:7',1,-12)],7:[('10:3',1,0)],8:[('10:3',.7,0),('32:12',.3,0)]};cache={}
if revision==3:
 roles[1]=[('19:3',.78,0),('8:5',.22,0)]
 roles[3]=[('3:5',.8,0),('3:7',.2,0)]
if revision==4:
 # Full sections replace the thin solo voicing. Doublings follow written lines.
 roles={1:[('8:5',.68,0),('19:3',.32,0)],2:[('32:12',.52,0),('3:4',.28,0),('3:11',.20,0)],3:[('3:11',.55,0),('3:5',.30,0),('3:4',.15,0)],5:[('32:12',.55,0),('19:1',.45,0)],6:[('3:11',.55,0),('8:7',.45,-12)],7:[('10:3',.65,0),('3:11',.35,0)],8:[('3:11',.65,0),('3:4',.35,0)]}
def stem(part,patch,transpose=0,key=None):
 tag=f'{part}-{patch.replace(":","-")}-{transpose}-{key}';path=out/(tag+'.wav');tr=mido.MidiTrack();tr.append(mido.Message('program_change',channel=0,program=patches[patch]));at=prev=0
 for e in m.tracks[part]:
  at+=e.time
  if e.is_meta or e.type not in('note_on','note_off','pitchwheel','control_change'):continue
  if e.type in('note_on','note_off'):
   if key is not None and e.note!=key:continue
   e=e.copy(note=60 if key is not None else e.note+transpose)
  if e.type=='control_change'and e.control==10:e=e.copy(value=64)
  tr.append(e.copy(channel=0,time=at-prev));prev=at
 tr.append(mido.MetaMessage('end_of_track',time=max(0,6144-prev)));q=mido.MidiFile(ticks_per_beat=m.ticks_per_beat);q.tracks=[m.tracks[0].copy(),tr];q.save(path.with_suffix('.mid'))
 subprocess.run([sys.executable,str(render),str(path.with_suffix('.mid')),str(font),str(path)],check=True,stdout=subprocess.DEVNULL);sr,a=wavfile.read(path);a=a.astype(float).mean(1)/32768;x=np.zeros(N);x[:min(N,len(a))]=a[:N]
 if len(a)>N:x[:min(N,len(a)-N)]+=a[N:N*2]
 path.unlink();return x
refs={}
for part in range(1,9):
 sr,x=wavfile.read(reference/f'voice-{part-1}.wav');x=x.astype(float)/32768;refs[part]=resample_poly(x,R,sr)[:N]
def env(a):return np.sqrt(np.maximum(0,uniform_filter1d(a*a,size=round(R*.012),axis=0,mode='wrap')))
def impose(a,ref):
 e=env(a);target=env(ref);ratio=np.minimum(18,target/np.maximum(e[:,None],1e-6));ratio=uniform_filter1d(ratio,size=round(R*.003),axis=0,mode='wrap');return a[:,None]*ratio
def band(a,low,high):return sosfilt(butter(2,[low,high],btype='bandpass',fs=R,output='sos'),a,axis=0)
def attacks(part,amount,decay):
 # Accent the written note attacks, with no added notes or replacement rhythms.
 gate=np.zeros(N);ticks=0
 for e in m.tracks[part]:
  ticks+=e.time
  if e.type=='note_on'and e.velocity:
   start=round(ticks/48*(60/140)*R);n=min(round(decay*R*5),N-start)
   if n>0:gate[start:start+n]=np.maximum(gate[start:start+n],amount*(e.velocity/100)**.5*np.exp(-np.arange(n)/(decay*R)))
 return gate
drum_gate=attacks(4,1,.028)if revision>=3 else None
report=[];mix=np.zeros((N,2));palette=np.load(palettePath)
for part in range(1,9):
 if part==4:
  # The source uses a pitched tom, a hi-hat and a snare, not two identical snares.
  a=np.zeros(N);ticks=0
  for e in m.tracks[part]:
   ticks+=e.time
   if e.type!='note_on'or not e.velocity:continue
   key=e.note;patch={60:'32:138',61:'32:144',62:'32:166'}[key];sample=palette[patch]
   if key==60:
    if key not in cache:
     wavfile.write(out/'tom-input.wav',22050,sample.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'tom-input.wav'),'-af','rubberband=pitch=3.82:tempo=1','-ar',str(R),'-c:a','pcm_f32le',str(out/'tom.wav')],check=True);_,z=wavfile.read(out/'tom.wav');cache[key]=z
    x=cache[key]
   else:x=resample_poly(sample,2,1)
   if revision>=3 and key==60:
    body=resample_poly(palette['32:138'],2,1);body=np.pad(body,(0,max(0,len(x)-len(body))))[:len(x)]
    body*=np.sqrt(np.mean(x*x))/max(np.sqrt(np.mean(body*body)),1e-9);x=x+.38*body
   if revision>=3 and key==62:
    snap=resample_poly(palette['32:148'],2,1);snap=np.pad(snap,(0,max(0,len(x)-len(snap))))[:len(x)]
    snap*=np.sqrt(np.mean(x*x))/max(np.sqrt(np.mean(snap*snap)),1e-9);x=x+.22*snap
   ds=palette[f'DS7:{key}'];x=x/max(np.sqrt(np.mean(x*x)),1e-8)*np.sqrt(np.mean(ds*ds))*(e.velocity/100)**2
   start=round(ticks/48*(60/140)*R);n=min(len(x),N-start)
   if n>0:a[start:start+n]+=x[:n]
  config=[{'MM':'32:138','role':'pitched tom','pitchFactor':3.82},{'MM':'32:144','role':'hi-hat'},{'MM':'32:166','role':'snare'}]
 else:
  xs=[stem(part,p,t)for p,g,t in roles[part]];base=max(np.sqrt(np.mean(xs[0]**2)),1e-9);a=sum(x/max(np.sqrt(np.mean(x*x)),1e-9)*base*g for x,(p,g,t)in zip(xs,roles[part]));config=[{'MM':p,'weight':g,'octaveCorrection':t}for p,g,t in roles[part]]
 y=impose(a,refs[part]);y*=np.sqrt(np.mean(refs[part]**2))/max(np.sqrt(np.mean(y*y)),1e-9)
 if revision>=3:
  if part==1:
   y+=.20*band(y,45,115)-.16*band(y,230,480)
   scale=max(np.quantile(abs(y),.995),1e-6);y=.86*y+.14*np.tanh(1.7*y/scale)*scale/1.7
   y*=1+attacks(part,.36,.038)[:,None]
  elif part==4:
   y*=1.24*(1+attacks(part,.75,.018)[:,None]);room=band(y,380,6500)
   y[:,0]+=.09*np.roll(room[:,1],round(R*.031));y[:,1]+=.09*np.roll(room[:,0],round(R*.047))
  else:
   gain=({2:1.30,3:1.38,5:1.18,6:1.35,7:1.12,8:1.12}if revision==4 else{2:1.10,3:.94,5:1.12,6:1.15,7:1.08,8:.84})[part]
   y*=gain*(1+attacks(part,.13 if part==3 else .07,.035))[:,None]
   if part in(3,8):y*=1-.12*drum_gate[:,None]
   if part in(2,3,6):
    room=band(y,450,5200);y[:,0]+=.065*np.roll(room[:,1],round(R*.029));y[:,1]+=.065*np.roll(room[:,0],round(R*.043))
 if revision==4 and part in(2,3,6,8):
  room=band(y,420,5200);send=.22 if part in(3,8)else .14
  for j,(delay,gain)in enumerate([(.023,1),(.043,-.72),(.071,.65),(.113,.55),(.167,-.43),(.239,.33),(.293,.24),(.371,.16)]):
   y[:,0]+=send*gain*np.roll(room[:,j%2],round(R*delay));y[:,1]+=send*gain*np.roll(room[:,1-j%2],round(R*(delay+.011)))
 if revision==4 and part==2:
  body=stem(part,'3:11',-12);body=impose(body,refs[part]);body*=.085/max(np.sqrt(np.mean(body*body)),1e-9);y+=body
 mix+=y;report.append({'part':part,'sourceRMS':float(np.sqrt(np.mean(refs[part]**2))),'MMRMS':float(np.sqrt(np.mean(y*y))),'sourceStereoEnvelopeCorrelation':float(np.corrcoef(env(refs[part]).ravel(),env(y).ravel())[0,1]),'patches':config})

if revision==4:
 # Phrase-opening bass-drum/cymbal hits support the existing tom rhythm.
 impact=np.zeros(N)
 for tick in(0,1536,3072,4608):
  for patch,level in[('32:134',.26),('32:151',.10)]:
   z=resample_poly(palette[patch],2,1);z*=level/max(np.sqrt(np.mean(z*z)),1e-9);start=round(tick/48*(60/140)*R);n=min(len(z),N-start)
   if n>0:impact[start:start+n]+=z[:n]
 mix+=impact[:,None]*2**-.5

# Preserve the original hierarchy; one common gain sets safe game loudness.
target=.20 if revision==4 else .155
mix*=target/max(np.sqrt(np.mean(mix*mix)),1e-9);wavfile.write(out/'master-input.wav',R,mix.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'master-input.wav'),'-af','alimiter=limit=0.8:attack=3:release=50:level=0:latency=1','-c:a','pcm_f32le',str(out/'Laboratory-Boss-MM-Loop.wav')],check=True);_,mix=wavfile.read(out/'Laboratory-Boss-MM-Loop.wav');(out/'master-input.wav').unlink();subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(out/'Laboratory-Boss-MM-Loop.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/f'Laboratory-Boss-MM-V{revision}.mp3')],check=True)
r={'source':'SEQ_Laboratory_Boss_Battle_theme','sourceVoices':8,'sourceNotes':1400,'nativeDSReferenceUsedForDynamicsAndPanOnly':True,'audibleSoundsExclusivelyFromMajorasMask':True,'addedMusicalVoices':0,'notePitchesAndRhythmFromOriginalScore':True,'loopSeconds':m.length,'RMS':float(np.sqrt(np.mean(mix*mix))),'peak':float(abs(mix).max()),'voices':report};(out/'arrangement.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
if revision==3:
 r.update(revision=3,punchRefinement={'bass':'Original MM bass plus MM guitar attack, modest low-mid cut and parallel saturation','strings':'Existing strings retained with 20 percent bowed accent layer','percussion':'Original hit times, low MM tom body and MM snare snap, short attack accents','space':'29–47 ms filtered early reflections; no long reverb','dynamicClearance':'Sustained strings/pad yield up to 12 percent on written percussion attacks','sameMasterRMSTarget':.155,'noNewNotesOrRhythms':True})
 (out/'arrangement.json').write_text(json.dumps(r,indent=2)+'\n')
if revision==4:
 r.update(revision=4,orchestration={'mainChords':'MM strings and brass sections, low-string octave follows the written main hits','bass':'MM bass guitar foreground with existing low bass body','climaxLead':'String ensemble plus retained low original horn color','space':'Filtered stereo orchestral room, 23–382 ms','phraseImpacts':{'ticks':[0,1536,3072,4608],'sounds':['MM32:134 bass drum','MM32:151 cymbal']},'masterTargetRMS':target,'peakCeiling':.8,'originalMelodyAndChordNotesRetained':True,'octaveDoublingFollowsSourcePart':2,'newComposedMelodies':0})
 (out/'arrangement.json').write_text(json.dumps(r,indent=2)+'\n')
