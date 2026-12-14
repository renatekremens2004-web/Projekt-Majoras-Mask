"""Transfer all supplied MIDI voices to MM-only samples, preserving timing and pitches."""
from pathlib import Path
import sys,json,ctypes as C,math,struct,subprocess,hashlib
import mido,numpy as np
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
src,font,pmap,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);patches=json.loads(pmap.read_text());score=mido.MidiFile(src);tempos={e.tempo for t in score.tracks for e in t if e.type=='set_tempo'};assert tempos=={315789};R=44100;length=round(score.length*R);N=length+2*R;sec=315789/1e6/score.ticks_per_beat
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
 release=.11 if patch in ('3:11','3:4','3:6') else .055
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
  if e.type=='note_on':on(synth,0,60 if key is not None else e.note,e.velocity);notes+=bool(e.velocity)
  elif e.type=='note_off':off(synth,0,60 if key is not None else e.note)
  elif e.type=='pitchwheel':pitch(synth,0,e.pitch+8192)
  elif e.control in (1,6,7,11,64,100,101):cc(synth,0,e.control,e.value)
 advance(N);free(synth);freeset(settings)
 # Fold only existing reverb/release tails across the musical boundary.
 signal[:2*R]+=signal[length:length+2*R];signal=signal[:length]
 audits.append({'sourceTrack':track,'MMpatch':patch,'drumSourceKey':key,'notes':notes,'timingAndPitchesPreserved':key is None,'drumHitTimesPreserved':key is not None});return signal
stems={};mix=np.zeros((length,2),np.float64)
for track,layers in roles.items():
 a=sum(level(render(track,patch),weight)for patch,weight in layers);a=band(a,28 if track==7 else 90 if track==6 else 130)
 if track in (0,1):a+=.18*band(a,1100,4200)
 if track==7:a+=.18*band(a,500,1500)
 if track==6:a-=.20*band(a,90,220)
 a=level(a,targets[track]);stems[track]=a
# Create space specifically for the written front line, keeping all other notes.
front=np.maximum(abs(stems[0]),abs(stems[1]));gate=np.clip(uniform_filter1d(front,round(.015*R))/.10,0,1)
for track in (2,3,4,5):stems[track]-=.12*gate*band(stems[track],1000,3500)
for track,a in stems.items():
 pan=pans[track];mix[:,0]+=a*math.sqrt(1-pan);mix[:,1]+=a*math.sqrt(pan)
drums=np.zeros(length)
for key,patch,gain in [(36,'32:136',.21),(38,'32:166',.16),(40,'32:166',.16),(42,'32:144',.06),(46,'32:144',.075),(49,'32:148',.10)]:
 if any(e.type=='note_on'and e.velocity and e.note==key for e in score.tracks[8]):drums+=level(render(8,patch,key),gain)
mix+=drums[:,None]*math.sqrt(.5)
# Compact room, with the direct signal dominant and no changes to note attacks.
wet=np.zeros_like(mix)
for delay,gain in [(.041,.045),(.073,.030),(.113,.018)]:
 d=round(delay*R);wet+=gain*np.roll(mix[:,::-1],d,axis=0)
mix+=wet;mix*=.24/math.sqrt(float(np.mean(mix*mix)));p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','pipe:0','-af','alimiter=limit=0.85:attack=1:release=45:level=0:latency=1','-f','f32le','pipe:1'],input=mix.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True);mix=np.frombuffer(p.stdout,dtype='<f4').reshape(-1,2).copy();mix*=min(1,.22/math.sqrt(float(np.mean(mix*mix))));assert np.isfinite(mix).all() and abs(mix).max()<=.85001
from scipy.io import wavfile
wavfile.write(out/'Tenna-MM-Loop.wav',R,mix);subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',str(out/'Tenna-MM-Loop.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'Tenna-MM.mp3')],check=True)
primary=sum(next(a['notes']for a in audits if a['sourceTrack']==track)for track in roles)+sum(a['notes']for a in audits if a['sourceTrack']==8)
assert primary==1048,primary
notes=sum(e.type=='note_on'and e.velocity>0 for t in score.tracks for e in t);assert notes==1048
r={'title':'MIKE, the BOARD, please!','sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'originalBPM':190,'originalTracks':10,'originalNotes':notes,'allOriginalTracksPresent':True,'allOriginalNoteOnsetsPreserved':True,'pitchedNoteTransposition':0,'allAudibleSamplesFromMajorasMask':True,'externalAuditionNotEmulatorRecording':True,'gameplayMusicNotYetActivated':True,'loopSeconds':len(mix)/R,'RMS':float(np.sqrt(np.mean(mix*mix))),'peak':float(abs(mix).max()),'roles':roles,'audits':audits,'partRMS':{str(k):float(np.sqrt(np.mean(a*a)))for k,a in stems.items()}}
(out/'Tenna-Musik.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
