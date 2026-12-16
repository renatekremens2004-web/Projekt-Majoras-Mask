"""Tenna V2 or V3. Supply the decoded sample directory as argument 5 for V3.
The approved V1 instrument layers and all original note pitches/onsets are retained.
"""
from pathlib import Path
import sys,json,ctypes as C,math,struct,subprocess,hashlib
import mido,numpy as np
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
samples=Path(sys.argv[5]) if len(sys.argv)==6 else None
src,font,pmap,out=map(Path,sys.argv[1:5]);out.mkdir(parents=True,exist_ok=True);patches=json.loads(pmap.read_text());score=mido.MidiFile(src);tempos={e.tempo for t in score.tracks for e in t if e.type=='set_tempo'};assert tempos=={315789};R=44100;length=round(score.length*R);N=length+2*R;sec=315789/1e6/score.ticks_per_beat
# Original ten-part transcription: sax, brass, saw/squares, keyboard, bass, drums, stinger.
roles={0:[('32:12',.70),('3:4',.30)],1:[('32:12',.50),('3:6',.50)],2:[('3:5',.70),('3:11',.30)],3:[('3:13',.75),('19:1',.25)],4:[('3:13',.75),('19:1',.25)],5:[('3:0',.75),('8:7',.25)],6:[('3:0',1)],7:[('8:5',.80),('19:3',.20)],9:[('3:11',1)]}
targets={0:.205,1:.18,2:.135,3:.13,4:.105,5:.115,6:.075,7:.255,9:.105};pans={0:.48,1:.56,2:.42,3:.67,4:.33,5:.61,6:.44,7:.50,9:.62};audits=[]
lib=C.CDLL('libfluidsynth.so.3');P=C.c_void_p;I=C.c_int;S=C.c_char_p
def bind(n,ret,*args):
 f=getattr(lib,n);f.restype=ret;f.argtypes=list(args);return f
newset=bind('new_fluid_settings',P);num=bind('fluid_settings_setnum',I,P,S,C.c_double);integer=bind('fluid_settings_setint',I,P,S,I);newsynth=bind('new_fluid_synth',P,P);load=bind('fluid_synth_sfload',I,P,S,I);select=bind('fluid_synth_program_select',I,P,I,I,I,I);on=bind('fluid_synth_noteon',I,P,I,I,I);off=bind('fluid_synth_noteoff',I,P,I,I);cc=bind('fluid_synth_cc',I,P,I,I,I);pitch=bind('fluid_synth_pitch_bend',I,P,I,I);write=bind('fluid_synth_write_float',I,P,I,P,I,I,P,I,I);free=bind('delete_fluid_synth',None,P);freeset=bind('delete_fluid_settings',None,P)
# Short releases on fast voices; longer tails only on the written string stinger.
sf=bytearray(font.read_bytes());chunks={}
def scan(a,z):
 while a+8<=z:
  tag=bytes(sf[a:a+4]);n=struct.unpack_from('<I',sf,a+4)[0]
  if tag==b'LIST':scan(a+12,a+8+n)
  else:chunks[tag]=(a+8,n)
  a+=8+n+(n&1)
scan(12,len(sf));inst,bags,gens=(chunks[k][0]for k in (b'inst',b'ibag',b'igen'))
for patch,index in patches.items():
 release=.16 if patch=='3:11' else .095 if patch in ('3:4','3:6','32:12') else .085 if patch=='3:13' else .075 if patch=='3:5' else .055
 if patch.startswith('32:') and int(patch.split(':')[1])>=128:release=.16
 a=struct.unpack_from('<H',sf,inst+index*22+20)[0];z=struct.unpack_from('<H',sf,inst+(index+1)*22+20)[0]
 for bag in range(a,z):
  first=struct.unpack_from('<H',sf,bags+bag*4)[0];last=struct.unpack_from('<H',sf,bags+(bag+1)*4)[0]
  for g in range(first,last):
   if struct.unpack_from('<H',sf,gens+g*4)[0]==38:struct.pack_into('<h',sf,gens+g*4+2,round(1200*math.log2(release)))
sfpath=out/'Tenna-MM-Palette.sf2';sfpath.write_bytes(sf)
def level(x,target):
 e=uniform_filter1d(x*x,round(.02*R));active=e>max(1e-12,float(e.max())*.015);rms=math.sqrt(float(np.mean(x[active]**2)))if active.any()else 0
 assert rms>1e-9;return x*(target/rms)
def band(a,low,high=None):return sosfilt(butter(2,[low,high]if high else low,btype='bandpass'if high else'highpass',fs=R,output='sos'),a)
def render(track,patch,key=None):
 settings=newset();num(settings,b'synth.sample-rate',R);num(settings,b'synth.gain',.4);integer(settings,b'synth.reverb.active',0);integer(settings,b'synth.chorus.active',0);integer(settings,b'synth.polyphony',256);synth=newsynth(settings);fid=load(synth,str(sfpath).encode(),1);assert select(synth,0,fid,0,patches[patch])==0;signal=np.zeros(N,np.float32);cursor=0;tick=0;notes=0
 def advance(target):
  nonlocal cursor
  target=min(target,N)
  while cursor<target:
   count=min(target-cursor,4096);l=np.empty(count,np.float32);r=np.empty(count,np.float32);assert write(synth,count,l.ctypes.data,0,1,r.ctypes.data,0,1)==0;signal[cursor:cursor+count]=(l+r)*.5;cursor+=count
 for e in score.tracks[track]:
  tick+=e.time
  if e.type not in ('note_on','note_off','control_change','pitchwheel'):continue
  if e.type in ('note_on','note_off') and key is not None and e.note!=key:continue
  advance(round(tick*sec*R))
  if e.type=='note_on':
   # Meter accents vary performance, while the written rhythm remains exact.
   step=round(tick/score.ticks_per_beat*4)%16
   accent=[1.10,.92,1.02,.94,1.05,.94,1.07,.97,1.07,.92,1.02,.94,1.06,.94,1.08,.97][step]
   velocity=0 if not e.velocity else max(1,min(127,round(e.velocity*(1+(accent-1)*(.5 if track==8 else 1)))))
   on(synth,0,60 if key is not None else e.note,velocity);notes+=bool(e.velocity)
  elif e.type=='note_off':off(synth,0,60 if key is not None else e.note)
  elif e.type=='pitchwheel':pitch(synth,0,e.pitch+8192)
  elif e.control in (1,6,7,11,64,100,101):cc(synth,0,e.control,e.value)
 advance(N);free(synth);freeset(settings)
 # Fold only existing reverb/release tails across the musical boundary.
 signal[:2*R]+=signal[length:length+2*R];signal=signal[:length]
 audits.append({'sourceTrack':track,'MMpatch':patch,'drumSourceKey':key,'notes':notes,'timingAndPitchesPreserved':key is None,'drumHitTimesPreserved':key is not None});return signal
def envelope(track,keys=None,decay=.024):
 env=np.zeros(length);tick=0
 for e in score.tracks[track]:
  tick+=e.time
  if e.type!='note_on' or not e.velocity or (keys is not None and e.note not in keys):continue
  at=round(tick*sec*R);count=min(length-at,round(decay*R*6))
  if count>0:env[at:at+count]=np.maximum(env[at:at+count],np.exp(-np.arange(count)/(decay*R)))
 return env
# Four written sections: 8 + 8 + 8 + 2 bars; exact source tempo is retained.
beat=np.arange(length)/R/(315789/1e6);section=np.minimum((beat//32).astype(int),3)
phrase={0:[.94,1.04,1.08,1.0],1:[.94,1.06,1.10,1.0],2:[.94,1.02,1.0,1.10],3:[.93,1.0,1.07,1.08],4:[.93,1.0,1.07,1.08],5:[.96,1.0,1.08,1.02],6:[.96,1.02,1.04,1.0],7:[.98,1.02,1.04,1.02],9:[1,1,1,1]}
pans.update({0:.43,1:.57,2:.32,3:.76,4:.24,5:.66,6:.38})
stems={};mix=np.zeros((length,2),np.float64)
for track,layers in roles.items():
 a=sum(level(render(track,patch),weight)for patch,weight in layers);a=band(a,28 if track==7 else 90 if track==6 else 130)
 if track in (0,1):a+=.18*band(a,1100,4200)
 if track==7:a+=.28*band(a,500,1500)
 if track==6:a-=.20*band(a,90,220)
 a=level(a,targets[track]);a*=uniform_filter1d(np.array(phrase[track])[section],round(.065*R),mode='wrap')
 if track in (0,1):a*=1+.18*envelope(track,decay=.018)
 stems[track]=a
front=np.maximum(abs(stems[0]),abs(stems[1]));gate=np.clip(uniform_filter1d(front,round(.015*R))/.10,0,1)
for track in (2,3,4,5):stems[track]-=.15*gate*band(stems[track],1000,3500)
low=sosfilt(butter(2,150,btype='lowpass',fs=R,output='sos'),stems[7]);stems[7]-=.13*envelope(8,{36},.035)*low
frontbus=np.zeros_like(mix);backbus=np.zeros_like(mix)
for track,a in stems.items():
 pan=pans[track];stereo=a[:,None]*np.sqrt([1-pan,pan]);mix+=stereo
 if track in(0,1):frontbus+=stereo
 elif track in(2,3,4,5,9):backbus+=stereo
# Audit all drum keys, including the 40 electric-snare hits absent from V1.
drumkeys={e.note for e in score.tracks[8]if e.type=='note_on'and e.velocity}
drummap={36:('32:136',.21),38:('32:166',.16),40:('32:166',.16)}
# Only the historical V2 renderer shares a preset for the two hats.
if not samples:drummap.update({42:('32:144',.06),46:('32:144',.075),49:('32:148',.10)})
assert drumkeys<=set(drummap)|({42,46,49} if samples else set())
drums=np.zeros(length);snare=np.zeros(length)
if samples:
 from cymbals import play
 mix+=play(samples,score,R,length,sec,out,audits)
for key in sorted(drumkeys & set(drummap)):
 patch,gain=drummap[key];a=level(render(8,patch,key),gain)
 if key in(36,38,40):a*=1+.28*envelope(8,{key},.014)
 drums+=a
 if key in(38,40):snare+=a
mix+=drums[:,None]*math.sqrt(.5)
# Front: a short early reflection. Back: wider, longer reflections with clear direct sound.
wet=np.zeros_like(mix)
for delay,gain in [(.019,.08),(.037,.05),(.061,.025)]:wet+=gain*np.roll(frontbus[:,::-1],round(delay*R),axis=0)
for delay,gain in [(.029,.14),(.053,.10),(.079,.07),(.113,.05),(.151,.035)]:wet+=gain*np.roll(backbus[:,::-1],round(delay*R),axis=0)
for delay,gain in [(.043,.10),(.079,.065),(.121,.035)]:wet+=gain*np.roll(snare[:,None]*np.sqrt([.6,.4]),round(delay*R),axis=0)
mix+=wet;mix*=.24/math.sqrt(float(np.mean(mix*mix)));p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','pipe:0','-af','alimiter=limit=0.85:attack=1:release=45:level=0:latency=1','-f','f32le','pipe:1'],input=mix.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True);mix=np.frombuffer(p.stdout,dtype='<f4').reshape(-1,2).copy();mix*=min(1,.22/math.sqrt(float(np.mean(mix*mix))));assert np.isfinite(mix).all() and abs(mix).max()<=.85001
from scipy.io import wavfile
wavfile.write(out/'Tenna-MM-Loop.wav',R,mix);subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(out/'Tenna-MM-Loop.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/('Tenna-MM-V3.mp3' if samples else 'Tenna-MM-V2.mp3'))],check=True)
primary=sum(next(a['notes']for a in audits if a['sourceTrack']==track)for track in roles)+sum(a['notes']for a in audits if a['sourceTrack']==8)
assert primary==1048,primary
notes=sum(e.type=='note_on'and e.velocity>0 for t in score.tracks for e in t);assert notes==1048
r={'revision':3 if samples else 2,'actualRenderedPrimaryNoteStarts':primary,'restoredSnareKey':40,'restoredSnareNotes':40,'performanceAccentsAdded':True,'instrumentLayersUnchangedFromV1':not bool(samples),'phrases':phrase,'depthBuses':'early front reflections, wider backing reflections, short snare chamber','title':'MIKE, the BOARD, please!','sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'originalBPM':190,'originalTracks':10,'originalNotes':notes,'allOriginalTracksPresent':True,'allOriginalNoteOnsetsPreserved':True,'pitchedNoteTransposition':0,'allAudibleSamplesFromMajorasMask':True,'externalAuditionNotEmulatorRecording':True,'gameplayMusicNotYetActivated':True,'loopSeconds':len(mix)/R,'RMS':float(np.sqrt(np.mean(mix*mix))),'peak':float(abs(mix).max()),'roles':roles,'audits':audits,'partRMS':{str(k):float(np.sqrt(np.mean(a*a)))for k,a in stems.items()}}
(out/'Tenna-Musik.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
