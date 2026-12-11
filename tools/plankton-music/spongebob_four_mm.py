"""Four original NDS scores, reorchestrated with the verified MM sample bank.

SOURCE_DIR MM.sf2 PATCHES.json OUT
External stereo auditions, not native-game captures. Original note attacks and
pitch classes are retained, with documented MM bass/sub octave doublings and
connected-phrase gates. No DS sample audio is read by this renderer.
"""
from pathlib import Path
from struct import unpack_from,pack_into
import ctypes as C
import hashlib,json,math,sys
import mido,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt

RATE=44100
SOURCE,FONT,PATCHFILE,OUT=map(Path,sys.argv[1:]);OUT.mkdir(parents=True,exist_ok=True)
PATCHES=json.loads(PATCHFILE.read_text());EXTRACTION=json.loads((SOURCE/'extraction.json').read_text())

def band(a,lo=None,hi=None):
    if lo:a=sosfilt(butter(2,lo,fs=RATE,btype='highpass',output='sos'),a,axis=0)
    if hi:a=sosfilt(butter(2,hi,fs=RATE,btype='lowpass',output='sos'),a,axis=0)
    return a.astype(np.float32)

def active(a):
    n=2205;v=a[:len(a)//n*n].reshape(-1,n);e=np.sqrt(np.mean(v*v,axis=1));mask=e>max(float(e.max())*.12,1e-10)
    assert mask.any(), 'An arranged voice is silent'
    return float(np.percentile(e[mask],70))

def level(a,g):return a*(g/active(a))

# Fixed short releases keep fast runs articulate while connected MM strings
# carry phrases. Only audition envelopes change; sample data/tuning is original.
sf=bytearray(FONT.read_bytes());chunks={}
def scan(a,z):
    while a+8<=z:
        tag=bytes(sf[a:a+4]);n=unpack_from('<I',sf,a+4)[0]
        if tag==b'LIST':scan(a+12,a+8+n)
        else:chunks[tag]=(a+8,n)
        a+=8+n+(n&1)
scan(12,len(sf));inst,bags,gens=(chunks[k][0]for k in(b'inst',b'ibag',b'igen'))
for patch,index in PATCHES.items():
    release=.16 if patch in('3:10','3:11','3:8')else .12 if patch in('3:4','3:5','3:6','3:14')else .065
    if patch.startswith('32:'):release=.045
    first=unpack_from('<H',sf,inst+index*22+20)[0];end=unpack_from('<H',sf,inst+(index+1)*22+20)[0]
    for bag in range(first,end):
        a=unpack_from('<H',sf,bags+bag*4)[0];z=unpack_from('<H',sf,bags+(bag+1)*4)[0]
        for g in range(a,z):
            if unpack_from('<H',sf,gens+g*4)[0]==38:pack_into('<h',sf,gens+g*4+2,round(1200*math.log2(release)))
SFPATH=OUT/'MM-Auswahl-Artikulation.sf2';SFPATH.write_bytes(sf)
lib=C.CDLL('libfluidsynth.so.3')
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=list(args);return f
P,I,S=C.c_void_p,C.c_int,C.c_char_p
new_settings=bind('new_fluid_settings',P);setnum=bind('fluid_settings_setnum',I,P,S,C.c_double);setint=bind('fluid_settings_setint',I,P,S,I)
new_synth=bind('new_fluid_synth',P,P);sfload=bind('fluid_synth_sfload',I,P,S,I);select=bind('fluid_synth_program_select',I,P,I,I,I,I)
noteon=bind('fluid_synth_noteon',I,P,I,I,I);noteoff=bind('fluid_synth_noteoff',I,P,I,I);cc=bind('fluid_synth_cc',I,P,I,I,I);bend=bind('fluid_synth_pitch_bend',I,P,I,I)
write=bind('fluid_synth_write_float',I,P,I,P,I,I,P,I,I);voices=bind('fluid_synth_get_active_voice_count',I,P)
delete_synth=bind('delete_fluid_synth',None,P);delete_settings=bind('delete_fluid_settings',None,P)

# voice: (MM patch, role/bus, active RMS target, pan, phrase connection).
# DS bank IDs are not GM IDs. The source bank was checked directly: program 5
# contains three tom samples; program 10 is kick/snare; program 19 is hi-hat.
CONFIG={
'BMovie-Level':{
 0:('3:11','lead',.18,.52,True),1:('3:13','patterns',.19,.39,False),2:('3:11','lead',.235,.50,True),3:('3:10','harmony',.115,.35,True),4:('3:15','patterns',.15,.62,False),5:('3:6','harmony',.115,.40,False),6:('19:1','patterns',.16,.67,False),8:('3:4','answer',.175,.54,True),11:('8:5','bassRiff',.16,.50,False),12:('3:11','echo',.065,.61,True)},
'BMovie-Chase':{
 1:('3:11','lead',.25,.50,True),2:('3:13','patterns',.205,.39,False),3:('3:4','harmony',.145,.56,True),6:('19:1','answer',.195,.64,False)},
'Invincible':{
 0:('3:11','lead',.255,.50,True),1:('3:13','patterns',.185,.38,False),3:('3:8','answer',.125,.64,False),4:('3:15','patterns',.15,.59,False),5:('3:4','harmony',.16,.44,True)},
'Level-Completed':{
 0:('3:8','sparkle',.16,.48,False),1:('3:5','lead',.255,.50,True),2:('3:11','answer',.21,.50,True),4:('3:14','patterns',.16,109/127,False),5:('3:15','patterns',.16,21/127,False)}
}
BASS={'BMovie-Level':(7,0),'BMovie-Chase':(0,-12),'Invincible':(2,-12),'Level-Completed':(3,-12)}
DRUMS={'BMovie-Level':{9:'toms',10:'hat'},'BMovie-Chase':{4:'kit',5:'toms',7:'hat'},'Invincible':{6:'kit'},'Level-Completed':{}}

all_reports={}
for title in('BMovie-Level','Level-Completed','BMovie-Chase','Invincible'):
    score=mido.MidiFile(SOURCE/(title+'-Original.mid'));ex=EXTRACTION[title]
    tempos={e.tempo for t in score.tracks for e in t if e.type=='set_tempo'};assert len(tempos)==1
    tempo=next(iter(tempos));spt=tempo/1e6/score.ticks_per_beat
    looping=ex['loop_ticks']is not None;seconds=ex['loop_ticks'][1]*spt if looping else score.length
    length=round(seconds*RATE);render_length=max(length,round(score.length*RATE))+round(1.*RATE)
    expected=set();covered=set();parts={};audits=[]
    for voice,track in enumerate(score.tracks[1:]):
        at=0;events=[];pending={};pairs=[]
        for e in track:
            at+=e.time
            if e.is_meta:continue
            events.append([at,e.copy()]);ix=len(events)-1
            if e.type=='note_on'and e.velocity:
                pending.setdefault((e.channel,e.note),[]).append(ix);expected.add((voice,ix))
            elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
                q=pending.get((e.channel,e.note),[])
                if q:pairs.append((q.pop(0),ix))
        assert not any(pending.values());parts[voice]=(events,pairs)

    def render(voice,patch,transpose=0,connected=False,key=None):
        original,pairs=parts[voice];events=[[at,e.copy(),i]for i,(at,e)in enumerate(original)];changes=0
        if connected:
            starts=sorted({original[a][0]for a,b in pairs})
            for a,b in pairs:
                tick=original[a][0];nxt=next((x for x in starts if x>tick),None)
                if nxt is not None and nxt-tick<=score.ticks_per_beat:
                    end=round(tick+(nxt-tick)*.88)
                    if end>events[b][0]:events[b][0]=end;changes+=1
        settings=new_settings();setnum(settings,b'synth.sample-rate',RATE);setnum(settings,b'synth.gain',.30)
        setint(settings,b'synth.reverb.active',0);setint(settings,b'synth.chorus.active',0);setint(settings,b'synth.polyphony',512)
        synth=new_synth(settings);fid=sfload(synth,str(SFPATH).encode(),0);assert fid>=0
        assert select(synth,0,fid,0,PATCHES[patch])==0;cc(synth,0,10,64)
        audio=np.zeros(render_length,np.float32);cursor=0;peak_voices=0;notes=0;count_onsets=[]
        def advance(stop):
            nonlocal cursor,peak_voices
            assert stop<=len(audio)
            while cursor<stop:
                n=min(4096,stop-cursor);left=np.empty(n,np.float32);right=np.empty(n,np.float32)
                assert write(synth,n,left.ctypes.data,0,1,right.ctypes.data,0,1)==0
                audio[cursor:cursor+n]=(left+right)*.5;cursor+=n;peak_voices=max(peak_voices,voices(synth))
        for tick,e,ix in sorted(events,key=lambda x:(x[0],x[1].type=='note_on'and bool(getattr(x[1],'velocity',0)))):
            if e.type in('note_on','note_off')and key is not None and e.note!=key:continue
            advance(round(tick*spt*RATE))
            if e.type in('note_on','note_off'):
                pitch=60 if key is not None else e.note+transpose;assert 0<=pitch<=127
                if e.type=='note_on'and e.velocity:
                    velocity=round(127*(e.velocity/127)**(.94 if key is not None else .84));assert noteon(synth,0,pitch,velocity)==0
                    covered.add((voice,ix));notes+=1;count_onsets.append((tick,e.note,pitch))
                else:noteoff(synth,0,pitch)
            elif e.type=='control_change'and e.control in(7,11,64,101,100,6,38):cc(synth,0,e.control,e.value)
            elif e.type=='pitchwheel':bend(synth,0,e.pitch+8192)
        advance(len(audio));delete_synth(synth);delete_settings(settings)
        assert notes and peak_voices<512 and np.isfinite(audio).all()and abs(audio).max()>0
        if looping:
            tail=audio[length:].copy();audio=audio[:length].copy();audio[:len(tail)]+=tail
        else:audio=audio[:n].copy()
        # Preserve the finite jingle's release, rather than wrapping it to its beginning.
        expected_notes=[(at,e.note,60 if key is not None else e.note+transpose)for at,e in original if e.type=='note_on'and e.velocity and(key is None or e.note==key)]
        assert count_onsets==expected_notes
        audits.append({'sourceVoice':voice,'originalDSprograms':ex['voices'][voice]['programs'],'MMpatch':patch,'octaveOrTranspose':transpose,'drumSourceKey':key,'renderedOriginalNoteOnsets':notes,'sourceAttacksPreserved':True,'pitchedNoteClassesPreserved':key is None and transpose%12==0,'originalPercussionHitTimesPreserved':key is not None,'connectedGateExtensions':changes,'maxAuditionVoices':peak_voices})
        return audio

    last_gate=max(at for events,pairs in parts.values()for at,e in events if e.type=='note_off')
    n=length if looping else min(render_length,round(last_gate*spt*RATE)+RATE)
    buses={k:np.zeros((n,2),np.float32)for k in('lead','answer','patterns','harmony','echo','sparkle','bass','bassRiff','drums')}
    part_levels=[]
    def add(voice,patch,bus,target,pan=.5,connected=False,shift=0,key=None):
        a=render(voice,patch,shift,connected,key)
        a=band(a,28 if bus in('bass','bassRiff')or(key is not None and patch=='32:138')else 130 if bus in('lead','answer','harmony')else 180)
        if bus in('lead','answer'):
            a-=.10*band(a,260,650);a+=.24*band(a,1100,4200)
        elif bus=='bassRiff':a+=.25*band(a,550,1800)
        elif bus not in('bass','drums'):a-=.10*band(a,260,650)
        a=level(a,target)
        buses[bus][:,0]+=a*math.sqrt(1-pan);buses[bus][:,1]+=a*math.sqrt(pan)
        part_levels.append({'voice':voice,'patch':patch,'bus':bus,'activeRMS':target,'pan':pan,'audibleRMS':float(np.sqrt(np.mean(a*a)))})
        return a

    for voice,(patch,bus,target,pan,connected)in CONFIG[title].items():add(voice,patch,bus,target,pan,connected)
    if title=='BMovie-Level':
        # The source melody passes to the keyboard/arpeggio voice in its middle
        # section. Carry that existing line with the same MM string colour.
        add(6,'3:11','lead',.195,.50,True)
    if title=='Invincible':add(0,'3:5','answer',.07,.52,True)
    if title=='Level-Completed':add(0,'3:15','sparkle',.065,.54)
    root,subshift=BASS[title]
    tuba=level(band(render(root,'3:7'),28,2400),.245)
    guitar=render(root,'8:5');guitar+=.25*band(guitar,550,1800);guitar=level(band(guitar,35),.12)
    bass=level(tuba+guitar,.295)+level(band(render(root,'19:0',subshift),28,105),.075)
    bass-=.10*band(bass,280,550)
    if title=='BMovie-Level':
        # The dedicated low bass enters only at the final third. Its earlier
        # fast riff already supplies the harmonic roots: double that existing
        # line in the MM bass register, then let the written root voice take over.
        riff_tuba=level(band(render(1,'3:7',-24),28,1800),.18)
        riff_guitar=level(band(render(1,'8:5',-24),32,2200),.095)
        riff_sub=level(band(render(1,'19:0',-24),28,105),.06)
        bass+=riff_tuba+riff_guitar+riff_sub
    buses['bass'][:,0]=buses['bass'][:,1]=bass*math.sqrt(.5)
    part_levels.append({'rootVoice':root,'sourceVoices':[root,1]if title=='BMovie-Level'else[root],'patches':['3:7','8:5','19:0'],'bus':'bass','activeRMS':float(active(bass)),'pan':.5,'audibleRMS':float(np.sqrt(np.mean(bass*bass)))})
    for voice,kind in DRUMS[title].items():
        keys=sorted({e.note for tick,e in parts[voice][0]if e.type=='note_on'and e.velocity})
        mapping={'kit':{60:(10,.145),61:(20,.105)},'toms':{60:(6,.105),61:(8,.105),62:(9,.09)},'hat':{60:(23,.040),61:(16,.040)}}[kind]
        assert set(keys)<=set(mapping),(title,voice,keys)
        for key in keys:
            native,target=mapping[key];add(voice,'32:'+str(128+native),'drums',target,.5 if kind!='toms'else{60:.40,61:.5,62:.6}[key],key=key)
    assert covered==expected,(title,'missing notes',expected-covered)
    # Modest presence-band separation leaves bass, attacks and backing audible.
    lead=(buses['lead']+buses['answer']).mean(1);env=sosfilt(butter(2,18,fs=RATE,output='sos'),np.abs(lead)).astype(np.float32)
    gate=np.clip(env/max(float(np.percentile(env,95)),1e-10),0,1)*.16
    for bus in('patterns','harmony','echo'):
        buses[bus]-=gate[:,None]*band(buses[bus],1100,4000)
    # Small space around the backing only. The melody and bass stay direct.
    mix=sum(buses.values())
    for delay,g in((.029,.03),(.047,.022)):
        shift=round(delay*RATE);mix[shift:]+=buses['harmony'][:-shift,::-1]*g
    # No per-section drops or blanket muting. Gentle bar-level balance keeps
    # quieter original handoffs legible without rewriting their orchestration.
    bar=round(4*tempo/1e6*RATE);energy=np.array([np.sqrt(np.mean(mix[a:min(n,a+bar)]**2))for a in range(0,n,bar)])
    valid=energy>1e-6;assert valid.any();median=float(np.median(energy[valid]));correction=np.ones(len(energy))
    correction[valid]=np.clip((median/energy[valid])**.22,.85,1.22)
    curve=np.interp(np.arange(n),np.arange(len(energy))*bar+bar*.5,correction)
    if not looping:curve[:]=1 # Keep a finite fanfare's own beginning and release.
    mix*=curve.astype(np.float32)[:,None]
    normalization=min(.075/max(float(np.sqrt(np.mean(mix**2))),1e-10),.76/max(float(abs(mix).max()),1e-10))
    mix*=normalization
    pcm=np.rint(mix*32768).astype('<i2');assert abs(pcm.astype(np.int32)).max()<32767
    wavfile.write(OUT/(title+'-MM-One-Loop.wav'if looping else title+'-MM.wav'),RATE,pcm)
    preview=np.tile(pcm,(2,1))if looping else pcm.copy()
    if looping:
        fade=round(.18*RATE);preview[-fade:]=np.rint(preview[-fade:].astype(float)*np.linspace(1,0,fade)[:,None]).astype('<i2')
    wavfile.write(OUT/(title+'-MM-Preview.wav'),RATE,preview)
    duration_windows=[]
    for at in range(0,min(length,n),RATE):
        block=pcm[at:min(length,at+RATE)].astype(float);duration_windows.append(float(np.sqrt(np.mean(block**2))))
    presence_windows=[]
    for at in range(0,n,bar):
        z=min(n,at+bar);l=band((buses['lead']+buses['answer'])[at:z],1100,4200);b=band((buses['patterns']+buses['harmony']+buses['echo'])[at:z],1100,4200)
        e=float(np.mean(l*l));back=float(np.mean(b*b))
        presence_windows.append({'startSeconds':at/RATE,'leadPresenceVsBacking_dB':float(10*np.log10((e+1e-14)/(back+1e-14))) if e>1e-12 else None})
    report={'presencePerBar':presence_windows,'sourceSequence':ex['sourceSequence'],'sourceMIDISHA256':hashlib.sha256((SOURCE/(title+'-Original.mid')).read_bytes()).hexdigest(),'originalSourceNotes':len(expected),'originalNoteOnsetsCovered':len(covered),'allOriginalNotesRepresented':True,'newComposedMelodiesOrRhythms':0,'MMsamplesOnly':True,'DSAudioUsed':False,'externalSoundFontAudition':True,'nativeGameRecording':False,'gameROMChanged':False,'tempoBPM':mido.tempo2bpm(tempo),'sourceScoreSeconds':seconds,'originalLoop':ex['loop_ticks'],'renderedCycleSeconds':len(pcm)/RATE,'previewSeconds':len(preview)/RATE,'previewLoops':2 if looping else 1,'finiteEndingHasReleaseTail':not looping,'finiteUnusedSequenceWaitTrimmed':not looping,'lastSourceNoteOffSeconds':last_gate*spt,'previewOnlyEndFadeSeconds':.18 if looping else 0,'peak':int(abs(pcm.astype(np.int32)).max()),'RMS':float(np.sqrt(np.mean(pcm.astype(float)**2))),'clippedSamples':0,'partMapping':audits,'partBalance':part_levels,'perSecondRMS':duration_windows,'nativeDSDrumsMappedByActualSampleType':{'DS5':'MM toms 6/8/9','DS10':'MM kick10/snare20','DS19':'MM hi-hat23/open16'},'modulationLimit':ex['modulation_limit']}
    (OUT/(title+'-arrangement.json')).write_text(json.dumps(report,indent=2));all_reports[title]=report
    print(title,'ready:',len(expected),'original notes;',round(len(preview)/RATE,3),'seconds;',int(abs(pcm.astype(np.int32)).max()),'peak',flush=True)
(OUT/'arrangements.json').write_text(json.dumps(all_reports,indent=2))
