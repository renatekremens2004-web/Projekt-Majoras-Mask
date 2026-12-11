"""Full-score MM audition with clear handoffs and optional legacy PCM passages.

OUT ORIGINAL.mid MM.sf2 PATCHES.json PREVIOUS_NATIVE.raw [--new-throughout]
With --new-throughout, PREVIOUS is the V11 WAV; remove the V10 inserts and
strengthen 18-27 seconds with the score's existing bass and backing notes.
Original notes are rendered per score part, so MIDI ports and the game's old
channel reduction cannot cut off or omit an independent orchestral part.
"""
from pathlib import Path
from struct import unpack_from, pack_into
import ctypes as C
import hashlib, json, math, sys
import mido
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

assert len(sys.argv) in (6,7), __doc__
new_throughout=len(sys.argv)==7
assert not new_throughout or sys.argv[6]=='--new-throughout'
version='V12' if new_throughout else 'V11'
out, source, font, patchfile, previous = map(Path,sys.argv[1:6])
out.mkdir(parents=True,exist_ok=True)
score=mido.MidiFile(source);patches=json.loads(patchfile.read_text())
tempos={e.tempo for t in score.tracks for e in t if e.type=='set_tempo'}
assert tempos=={285714} and score.ticks_per_beat==480
rate=44100;seconds=score.length;length=round(seconds*rate);spt=285714/1e6/480

def band(a,lo=None,hi=None):
    if lo:a=sosfilt(butter(2,lo,fs=rate,btype='highpass',output='sos'),a,axis=0)
    if hi:a=sosfilt(butter(2,hi,fs=rate,btype='lowpass',output='sos'),a,axis=0)
    return a.astype(np.float32)

def active_rms(a):
    n=2205;v=a[:len(a)//n*n].reshape(-1,n)
    e=np.sqrt(np.mean(v*v,axis=1));return float(np.percentile(e[e>max(e.max()*.12,1e-10)],70))

def level(a,target):return a*(target/max(active_rms(a),1e-10))

def note_pairs(track):
    at=0;events=[];pending={};pairs=[]
    for e in track:
        at+=e.time
        if e.is_meta or e.type not in ('note_on','note_off','control_change','program_change','pitchwheel'):continue
        events.append([at,e.copy()]);i=len(events)-1
        if e.type=='note_on' and e.velocity:pending.setdefault((e.channel,e.note),[]).append(i)
        elif e.type=='note_off' or (e.type=='note_on' and not e.velocity):
            q=pending.get((e.channel,e.note),[])
            if q:pairs.append((q.pop(0),i))
    assert not any(pending.values())
    return events,pairs

parts={i:note_pairs(t) for i,t in enumerate(score.tracks)}

def activity(i):
    a=np.zeros(length,np.float32);events,pairs=parts[i]
    for on,off in pairs:
        start=round(events[on][0]*spt*rate);end=min(length,round(events[off][0]*spt*rate))
        a[start:end]=1
    # A slow release prevents the handoff controller fluttering between quick notes.
    step=2205;env=np.max(a[:len(a)//step*step].reshape(-1,step),axis=1)
    for n in range(1,len(env)):env[n]=max(env[n],env[n-1]*.70)
    return np.interp(np.arange(length)/step,np.arange(len(env)),env).astype(np.float32)

# Audition envelopes only; all sample waveforms and tunings remain original MM.
sf=bytearray(font.read_bytes());chunks={}
def scan(a,z):
    while a+8<=z:
        tag=bytes(sf[a:a+4]);n=unpack_from('<I',sf,a+4)[0]
        if tag==b'LIST':scan(a+12,a+8+n)
        else:chunks[tag]=(a+8,n)
        a+=8+n+(n&1)
scan(12,len(sf));inst,bags,gens=(chunks[k][0]for k in (b'inst',b'ibag',b'igen'))
for patch,index in patches.items():
    release=.11 if patch in ('3:10','3:11') else .065
    if patch.startswith('32:'):release=.035 if patch=='32:151' else .08
    first=unpack_from('<H',sf,inst+index*22+20)[0];end=unpack_from('<H',sf,inst+(index+1)*22+20)[0]
    for bag in range(first,end):
        a=unpack_from('<H',sf,bags+bag*4)[0];z=unpack_from('<H',sf,bags+(bag+1)*4)[0]
        for g in range(a,z):
            if unpack_from('<H',sf,gens+g*4)[0]==38:pack_into('<h',sf,gens+g*4+2,round(1200*math.log2(release)))
sfpath=out/'MM-Orchester-Ausklang.sf2';sfpath.write_bytes(sf)

lib=C.CDLL('libfluidsynth.so.3')
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=list(args);return f
P,I,S=C.c_void_p,C.c_int,C.c_char_p
new_settings=bind('new_fluid_settings',P)
setnum=bind('fluid_settings_setnum',I,P,S,C.c_double)
setint=bind('fluid_settings_setint',I,P,S,I)
new_synth=bind('new_fluid_synth',P,P)
sfload=bind('fluid_synth_sfload',I,P,S,I)
select=bind('fluid_synth_program_select',I,P,I,I,I,I)
noteon=bind('fluid_synth_noteon',I,P,I,I,I)
noteoff=bind('fluid_synth_noteoff',I,P,I,I)
cc=bind('fluid_synth_cc',I,P,I,I,I)
bend=bind('fluid_synth_pitch_bend',I,P,I,I)
write=bind('fluid_synth_write_float',I,P,I,P,I,I,P,I,I)
voices=bind('fluid_synth_get_active_voice_count',I,P)
delete_synth=bind('delete_fluid_synth',None,P)
delete_settings=bind('delete_fluid_settings',None,P)
audits=[]

def render(part,patch,transpose=0,connected=False,key=None):
    events,pairs=parts[part];events=[[t,e.copy()]for t,e in events]
    if key is not None:
        # Drum extraction keeps the score's original hit times and velocities.
        accepted={a for a,b in pairs if events[a][1].note==key};ends={b for a,b in pairs if a in accepted}
        events=[[t,e]for i,(t,e)in enumerate(events)if e.type not in ('note_on','note_off') or i in accepted or i in ends]
        pairs=[]
    changes=0
    if connected:
        starts={ch:sorted(set(events[a][0]for a,b in pairs if events[a][1].channel==ch))for ch in {e.channel for t,e in events}}
        for a,b in pairs:
            t=events[a][0];nxt=next((x for x in starts[events[a][1].channel]if x>t),None)
            if nxt is not None and nxt-t<=480:
                target=round(t+(nxt-t)*.91)
                if target>events[b][0]:events[b][0]=target;changes+=1
    channels={ch:i for i,ch in enumerate(sorted({e.channel for t,e in events}))}
    settings=new_settings();setnum(settings,b'synth.sample-rate',rate);setnum(settings,b'synth.gain',.30)
    setint(settings,b'synth.reverb.active',0);setint(settings,b'synth.chorus.active',0);setint(settings,b'synth.polyphony',512)
    synth=new_synth(settings);fid=sfload(synth,str(sfpath).encode(),0);assert fid>=0
    for ch in channels.values():assert select(synth,ch,fid,0,patches[patch])==0;cc(synth,ch,10,64)
    audio=np.zeros(length+rate//2,np.float32);cursor=0;peak_voices=0;note_count=0
    def advance(stop):
        nonlocal cursor,peak_voices
        stop=min(stop,len(audio))
        while cursor<stop:
            n=min(4096,stop-cursor);left=np.empty(n,np.float32);right=np.empty(n,np.float32)
            assert write(synth,n,left.ctypes.data,0,1,right.ctypes.data,0,1)==0
            audio[cursor:cursor+n]=(left+right)*.5;cursor+=n;peak_voices=max(peak_voices,voices(synth))
    original_onsets=[];rendered_onsets=[]
    for tick,e in sorted(events,key=lambda x:(x[0],x[1].type=='note_on'and bool(getattr(x[1],'velocity',0)))):
        advance(round(tick*spt*rate));ch=channels[e.channel]
        if e.type in ('note_on','note_off'):
            pitch=60 if key is not None else e.note+transpose
            assert 0<=pitch<=127
            if e.type=='note_on'and e.velocity:
                velocity=round(127*(e.velocity/127)**(.94 if key is not None else .84));noteon(synth,ch,pitch,velocity);note_count+=1
                original_onsets.append((tick,e.note));rendered_onsets.append((tick,pitch))
            else:noteoff(synth,ch,pitch)
        elif e.type=='control_change'and e.control in (7,11,64):cc(synth,ch,e.control,e.value)
        elif e.type=='pitchwheel':bend(synth,ch,e.pitch+8192)
    advance(len(audio));delete_synth(synth);delete_settings(settings)
    assert note_count and np.isfinite(audio).all()and abs(audio).max()>0 and peak_voices<512
    if key is None:assert [(t,k+transpose)for t,k in original_onsets]==rendered_onsets
    tail=audio[length:];audio=audio[:length].copy();audio[:len(tail)]+=tail
    audits.append({'part':part,'MMpatch':patch,'octaveOrTranspose':transpose,'notes':note_count,'extendedPhraseGates':changes,'maxAuditionVoices':peak_voices,'originalOnsetsPreserved':True})
    return audio

groups={k:np.zeros((length,2),np.float32)for k in ('lead','harmony','patterns','bass','drums')}
def add(group,a,target,pan=.5,lo=150,hi=None):
    a=band(a,lo,hi)
    if group!='bass':a-=.12*band(a,260,650)
    a=level(a,target)
    groups[group][:,0]+=a*math.sqrt(1-pan);groups[group][:,1]+=a*math.sqrt(pan)
    return a

main=activity(29);root=activity(33)
# part, MM colour, group, level, pan, pitch placement
config={0:('3:11','lead',.10,.44,-12),1:('3:12','harmony',.040,.27,0),2:('3:12','harmony',.035,.73,0),3:('19:1','patterns',.065,.36,0),4:('3:13','harmony',.055,.33,0),5:('3:13','harmony',.050,.68,0),6:('3:3','harmony',.045,.30,0),7:('3:13','harmony',.060,.72,0),8:('3:11','lead',.095,.56,0),9:('3:4','harmony',.060,.64,0),10:('3:7','harmony',.060,.43,0),11:('3:4','harmony',.040,.65,0),12:('3:5','harmony',.035,.30,0),13:('3:6','harmony',.035,.70,0),14:('3:6','harmony',.040,.40,0),15:('3:7','harmony',.045,.65,0),16:('8:5','harmony',.045,.50,0),17:('3:8','patterns',.055,.72,-12),18:('3:15','patterns',.060,.30,-12),19:('19:1','patterns',.095,.65,0),20:('3:15','patterns',.150,.43,0),21:('32:134','drums',.045,.50,12),22:('3:8','patterns',.045,.65,0),27:('19:1','patterns',.075,.33,0),28:('3:13','harmony',.070,.60,0),29:('3:11','lead',.245,.50,0),30:('3:10','harmony',.085,.64,0),31:('3:10','harmony',.065,.33,0),32:('3:10','harmony',.070,.52,0)}
for part,(patch,group,target,pan,shift)in config.items():
    a=render(part,patch,shift,connected=part in (0,8,29,30))
    a=band(a,150 if group=='lead'else 110)
    if group=='lead':
        a+=.25*band(a,1200,4800)
        a=level(a,target)
        if part in (0,8):a*=1+.9*(1-main)
        # Already normalized; add() relevels before the handoff, so accumulate here.
        groups[group][:,0]+=a*math.sqrt(1-pan);groups[group][:,1]+=a*math.sqrt(pan)
    else:add(group,a,target,pan,lo=160 if group=='harmony'else 250)
    print('Rendered original score part',part,patch,flush=True)

# The score passes the tune to the vibraphone/piano line around 1:31-1:50,
# and briefly to the oboe line elsewhere. Keep the same MM lead identity there.
first=activity(0);answer=activity(8);keys=activity(19)
for part,target,mask in [(19,.235,(1-main)*(1-first)*(1-answer)),(3,.21,(1-main)*(1-first)*(1-answer)*(1-keys))]:
    a=band(render(part,'3:11',connected=True),150)
    a+=.25*band(a,1200,4800);a=level(a,target)*mask
    groups['lead'][:,0]+=a*math.sqrt(.5);groups['lead'][:,1]+=a*math.sqrt(.5)

# The old reduction used a flute/native wave for low parts. Use MM's real tuba
# and bass guitar here, plus the SAME original low figure as a sub layer.
tuba=level(band(render(33,'3:7'),28,2400),.245)
guitar=render(33,'8:5');guitar+=.25*band(guitar,550,1800);guitar=level(band(guitar,35),.125)
bass=level(tuba+guitar,.305)+level(band(render(33,'19:0'),28,105),.09)
backup=level(band(render(31,'8:5',-12),28),.19)+level(band(render(31,'19:0',-12),28,105),.065)
bass+=backup*(1-root)*.95
groups['bass'][:,0]=groups['bass'][:,1]=bass*math.sqrt(.5)

# Translate original drum hits only. The drum table is original MM font 32.
drum_map={35:10,36:10,37:20,38:20,40:20,42:23,44:23,46:16,43:6,45:8,47:9,48:9,50:9,49:38,51:37,52:38,54:23,57:38,81:23,84:23}
for part in (23,24,25,26):
    keys=sorted({e.note for t,e in parts[part][0]if e.type=='note_on'and e.velocity})
    for key in keys:
        drum=drum_map.get(key,23);target=.14 if drum==10 else .105 if drum==20 else .040 if drum in (23,16)else .065
        if part!=26:target*=.65
        add('drums',render(part,'32:'+str(128+drum),key=key),target,.5,lo=28 if drum==10 else 120)
    print('Rendered original percussion part',part,flush=True)

# Give the lead space in its presence band, while retaining every backing part.
lead_mono=groups['lead'].mean(axis=1)
env=sosfilt(butter(2,18,fs=rate,output='sos'),np.abs(lead_mono)).astype(np.float32)
gate=np.clip(env/max(np.percentile(env,95),1e-10),0,1)*.20
for name in ('harmony','patterns'):
    groups[name]-=gate[:,None]*band(groups[name],1200,4400)
mix=sum(groups.values())
# Short room reflections, below the dry musical detail.
for delay,gain in ((.029,.035),(.047,.025)):
    n=round(delay*rate);mix[n:]+=groups['harmony'][:-n,::-1]*gain

# Gentle phrase-level control, never a global dip at 2:42. Keep note attacks.
bar=round(4*285714/1e6*rate);energy=[]
for a in range(0,length,bar):energy.append(float(np.sqrt(np.mean(mix[a:a+bar]**2))))
energy=np.array(energy);median=float(np.median(energy[energy>1e-8]));correction=np.clip((median/np.maximum(energy,1e-8))**.35,.8,1.35)
curve=np.interp(np.arange(length),np.arange(len(energy))*bar+bar*.5,correction)
gain=.066/max(float(np.sqrt(np.mean(mix**2))),1e-10)
applied_gain=np.asarray(curve*gain,np.float32)
mix*=applied_gain[:,None]
# The score intentionally thins out for its piccolo/vibraphone solo. Project
# those existing notes rather than inventing a bass or drum line in its rests.
intensity=[(0.,8.,1.12),(18.,26.,1.12),(91.42848,109.714176,1.65)]
for a,z,mult in intensity:
    aa,zz=round(a*rate),round(z*rate);fade=round(.40*rate);g=np.zeros(length,np.float32);g[aa:zz]=1
    if aa>=fade:g[aa-fade:aa]=.5-.5*np.cos(np.linspace(0,np.pi,fade))
    g[zz:min(length,zz+fade)]=(.5+.5*np.cos(np.linspace(0,np.pi,fade)))[:max(0,min(fade,length-zz))]
    mix*=1+(mult-1)*g[:,None]
    applied_gain*=1+(mult-1)*g
section_changes=[]
if new_throughout:
    # The score's double bass rests here, while viola/low strings carry the
    # running bass figure. Reinforce those SAME notes with MM tuba; no new riff.
    a,z=18.,27.;aa,zz=round(a*rate),round(z*rate);fade=round(.40*rate)
    pressure=np.zeros(length,np.float32);pressure[aa:zz]=1
    pressure[aa-fade:aa]=.5-.5*np.cos(np.linspace(0,np.pi,fade))
    pressure[zz:zz+fade]=.5+.5*np.cos(np.linspace(0,np.pi,fade))
    tuba_drive=level(band(render(31,'3:7',-12),28,1800),.155)
    delta=.12*groups['lead']+.30*groups['patterns']+.10*groups['harmony']+.15*groups['bass']
    delta+=tuba_drive[:,None]*math.sqrt(.5)
    mix+=delta*(pressure*applied_gain)[:,None]
    section_changes=[{'start':a,'end':z,'outerFadesSeconds':.4,'existingLowFigurePart':31,'MMbassPatch':'3:7','bassTranspose':-12,'leadExtra':.12,'patternsExtra':.30,'harmonyExtra':.10,'existingBassExtra':.15,'newComposedNotes':0}]
    # The original score pares back to piccolo/vibraphone here. Keep their
    # actual phrases, but give the existing keyboard figure a bass-guitar
    # register and the upper melody a lower string body, instead of a thin solo.
    a,z=88.,110.;aa,zz=round(a*rate),round(z*rate)
    pressure=np.zeros(length,np.float32);pressure[aa:zz]=1
    pressure[aa-fade:aa]=.5-.5*np.cos(np.linspace(0,np.pi,fade))
    pressure[zz:zz+fade]=.5+.5*np.cos(np.linspace(0,np.pi,fade))
    arp_body=level(band(render(19,'8:5',-24),32,2600),.18)
    solo_body=level(band(render(0,'3:11',-24,connected=True),160,4000),.115)
    key_attack=level(band(render(19,'3:15'),500,6000),.065)
    delta=(arp_body+solo_body+key_attack)[:,None]*math.sqrt(.5)
    delta=delta+.10*groups['lead']+.10*groups['patterns']+.20*groups['drums']
    mix+=delta*(pressure*applied_gain)[:,None]
    section_changes.append({'start':a,'end':z,'outerFadesSeconds':.4,'existingKeyboardArpeggioPart':19,'keyboardMMbassPatch':'8:5','keyboardBassTranspose':-24,'existingPiccoloMelodyPart':0,'lowerStringPatch':'3:11','lowerStringTranspose':-24,'keyAttackPatch':'3:15','leadExtra':.10,'patternsExtra':.10,'drumsExtra':.20,'newComposedNotes':0})
peak=float(abs(mix).max())
if peak>.75:mix*=.75/peak

reference=np.load(previous) if previous.suffix=='.npz' else None
if previous.suffix=='.wav':
    old_rate,old=wavfile.read(previous);assert old_rate==rate and old.dtype==np.int16
else:old=reference['pcm'] if reference is not None else np.fromfile(previous,dtype='<i2').reshape(-1,2)
assert len(old)>=length
old=old[:length]
protected=[] if new_throughout else [(36.,52.),(55.,73.)];blend=np.zeros(length,np.float32)
for a,z in protected:
    start,end=round(a*rate),round(z*rate);fade=round(.40*rate)
    blend[start:end]=1
    blend[start-fade:start]=np.maximum(blend[start-fade:start],.5-.5*np.cos(np.linspace(0,np.pi,fade)))
    blend[end:end+fade]=np.maximum(blend[end:end+fade],.5+.5*np.cos(np.linspace(0,np.pi,fade)))
mix=mix*(1-blend[:,None])+(old.astype(np.float32)/32768)*blend[:,None]
pcm=np.clip(np.rint(mix*32768),-32768,32767).astype('<i2')
preserved=[]
for a,z in protected:
    aa,zz=round(a*rate),round(z*rate);assert np.array_equal(pcm[aa:zz],old[aa:zz])
    preserved.append({'start':a,'end':z,'PCMIdentical':True,'SHA256':hashlib.sha256(pcm[aa:zz].tobytes()).hexdigest()})
assert abs(pcm.astype(float)).max()<32767
unchanged_outside=None
if new_throughout:
    changed=np.zeros(length,bool)
    for a,z in [(17.6,27.4),(35.6,52.4),(54.6,73.4),(87.6,110.4)]:changed[round(a*rate):round(z*rate)]=True
    unchanged_outside=bool(np.array_equal(pcm[~changed],old[~changed]))
    assert unchanged_outside, 'Unexpected change outside requested sections'
wavfile.write(out/('Spider-Dance-MM-'+version+'.wav'),rate,pcm)
windows=[]
for a,z in [(0,8),(8,18),(18,26),(26,35),(36,52),(55,73),(73,91),(91,110),(103,107),(120,137),(137,146),(146,155),(155,162.28),(162.28,164.57),(164.57,183),(183,201.14)]:
    aa,zz=round(a*rate),round(z*rate);chunk=pcm[aa:zz].astype(float);prior=old[aa:zz].astype(float)
    l=band(groups['lead'][aa:zz],1200,4400);b=band((groups['harmony']+groups['patterns'])[aa:zz],1200,4400)
    windows.append({'start':a,'end':z,'RMS':float(np.sqrt(np.mean(chunk**2))),'previousRMS':float(reference['priorRMS'][len(windows)]) if reference is not None else float(np.sqrt(np.mean(prior**2))),('baseOrchestrationLeadPresenceVsHarmonicBacking_dB' if new_throughout else 'leadPresenceVsHarmonicBacking_dB'):None if (a,z)in protected else float(10*np.log10((np.mean(l*l)+1e-15)/(np.mean(b*b)+1e-15)))})
report={'version':version,'previousAuditionSHA256':hashlib.sha256(previous.read_bytes()).hexdigest(),'legacyV10InsertsRemoved':new_throughout,'focusedSectionChanges':section_changes,'outsideRequestedSectionsPCMIdenticalToV11':unchanged_outside,'sourceMIDI_SHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'weakPassageIntensity':intensity,'newUnprotectedPeakBeforeSafety':peak,'leadHandoffParts':[29,0,8,19,3],'sourceScoreNotes':sum(e.type=='note_on'and e.velocity>0 for t in score.tracks for e in t),'scorePartsRendered':sorted({a['part']for a in audits}),'sourceNoteOnsetsPreserved':True,'newComposedMelodiesOrRhythms':0,'MMsamplesOnly':True,'DSPCMUsed':False,'generatedOscillatorAudioUsed':False,'protectedNativePCM':preserved,'fullSeconds':len(pcm)/rate,'sampleRate':rate,'peak':int(abs(pcm.astype(float)).max()),'RMS':float(np.sqrt(np.mean(pcm.astype(float)**2))),'parts':audits,'windows':windows,'previewIsExternalMMRenderWithPreservedNativePassages':not new_throughout}
if new_throughout:
    report['requestedSectionLevels']=[]
    for a,z in [(18,27),(36,52),(55,73),(88,110)]:
        aa,zz=round(a*rate),round(z*rate)
        report['requestedSectionLevels'].append({'start':a,'end':z,'RMS':float(np.sqrt(np.mean(pcm[aa:zz].astype(float)**2))),'previousRMS':float(np.sqrt(np.mean(old[aa:zz].astype(float)**2)))})
(out/'arrangement.json').write_text(json.dumps(report,indent=2))
print('Full-score '+version+' ready. Legacy inserts removed.' if new_throughout else 'Full-score V11 ready. Protected native PCM passages identical.',flush=True)
