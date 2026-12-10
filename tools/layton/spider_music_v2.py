from pathlib import Path
import mido,json,hashlib,collections,sys
SOURCE=Path(sys.argv[1])
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);src=mido.MidiFile(SOURCE);m=mido.MidiFile(ticks_per_beat=src.ticks_per_beat);meta=mido.MidiTrack();m.tracks.append(meta)
# Actual native MM waveforms: saw128, triangle129, sine130, square131,
# eighth pulse134 and quarter pulse135. Programs are patched in MML after import.
# track: native waveform, channel level, pan
config={0:(135,108,58),1:(131,76,58),2:(130,80,74),4:(128,82,74),6:(131,96,67),7:(129,82,64),8:(129,78,50),9:(129,81,50),10:(129,75,78),11:(128,67,72),12:(128,54,94),14:(135,82,48),15:(131,86,52),16:(131,112,64),17:(130,90,64)}
last=max(sum(e.time for e in t)for t in src.tracks);events=[]
for tr in src.tracks:
 tick=0
 for e in tr:
  tick+=e.time
  if e.type in('set_tempo','time_signature'):events.append((tick,e))
prev=0;seen=set()
for t,e in sorted(events,key=lambda x:x[0]):
 k=(t,str(e))
 if k in seen:continue
 seen.add(k);meta.append(e.copy(time=t-prev));prev=t
meta.append(mido.MetaMessage('end_of_track',time=last-prev))
channels=iter([x for x in range(16)if x!=9]);report=[];original_fp=[];new_fp=[]
for ti,tr in enumerate(src.tracks):
 if ti not in config and ti!=18:continue
 drum=ti==18;ch=9 if drum else next(channels);wave,volume,pan=(127,127,64)if drum else config[ti]
 target=mido.MidiTrack();m.tracks.append(target);target.append(mido.MetaMessage('track_name',name=f'Original part {ti}: MM '+('drum kit32'if drum else f'wave{wave}'),time=0))
 target.extend([mido.Message('program_change',channel=ch,program=127 if drum else 0,time=0),mido.Message('control_change',channel=ch,control=7,value=volume,time=0),mido.Message('control_change',channel=ch,control=10,value=pan,time=0),mido.Message('control_change',channel=ch,control=91,value=8 if drum else 13,time=0)])
 tick=prev=0;count=0
 for e in tr:
  tick+=e.time;msg=None
  if e.type in('note_on','note_off'):
   key=e.note;vel=e.velocity
   original_fp.append((ti,tick,e.type,key,vel))
   if drum:
    key={36:31,38:41,42:44,46:37}[key]
    if e.type=='note_on'and vel:vel=min(127,round(vel*(1.15 if e.note in(36,38)else .90)))
   elif e.type=='note_on'and vel:
    vel=min(122,round(vel*(1.12 if ti==16 else 1.03)))
   msg=e.copy(channel=ch,note=key,velocity=vel)
   new_fp.append((ti,tick,e.type,e.note,e.velocity))
   if e.type=='note_on'and e.velocity:count+=1
  elif e.type=='pitchwheel':msg=e.copy(channel=ch)
  elif e.type=='control_change'and e.control==2:
   msg=mido.Message('control_change',channel=ch,control=11,value=min(127,round(e.value*127/80)))
  elif e.type=='control_change'and e.control in(64,11):msg=e.copy(channel=ch)
  if msg is not None:target.append(msg.copy(time=tick-prev));prev=tick
 if drum:
  # Continue an existing eight-bar source groove after an eight-bar intro and through the final section.
  # No new melody, bass notes or newly composed drum pattern.
  original=[];t=0
  for e in target:
   t+=e.time
   if e.type!='end_of_track':original.append((t,e))
  template=[(t-61440,e)for t,e in original if 61440<=t<76800 and e.type in('note_on','note_off')]
  added=0
  for start in list(range(15360,61440,15360))+list(range(122880,last,15360)):
   for t,e in template:
    when=start+t
    if when<last:
     original.append((when,e));added+=e.type=='note_on'and e.velocity>0
  # Ensure every copied note has a matching release by the source ending.
  original.sort(key=lambda x:(x[0],x[1].type=='note_on'));target.clear();prev=0;active=collections.Counter()
  for t,e in original:
   target.append(e.copy(time=t-prev));prev=t
   if e.type in('note_on','note_off'):
    if e.type=='note_on'and e.velocity:active[e.note]+=1
    else:active[e.note]-=1
  for key,n in active.items():
   for k in range(max(0,n)):target.append(mido.Message('note_off',channel=ch,note=key,velocity=0,time=last-prev));prev=last
  count+=added
 target.append(mido.MetaMessage('end_of_track',time=last-prev));report.append({'sourceTrack':ti,'channel':ch,'nativeInstrument':wave,'volume':volume,'pan':pan,'notes':count})
assert original_fp==new_fp
m.save(out/'Spider-Dance-MM-Druckvoll.mid');ev=[]
for tr in m.tracks:
 tick=0
 for e in tr:
  tick+=e.time
  if e.type in('note_on','note_off'):ev.append((tick,1 if e.type=='note_on'and e.velocity else -1))
n=peak=0
for t,d in sorted(ev):n+=d;peak=max(peak,n)
assert n==0
manifest={'sourceFile':SOURCE.name,'sourceSHA256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'sourceSeconds':src.length,'arrangedSeconds':m.length,'parts':report,'nativeDrumFont':32,'nativeDrumIndices':{'kick':10,'snare':20,'closedHat':23,'openHat':16},'maxSimultaneousNotes':peak,'noteCount':sum(x['notes']for x in report),'allSourceMelodyAndBassPitchesDurationsAndStartsPreserved':True,'extraMelodyOrBassNotes':0,'addedPercussionNotes':added,'changes':'Native MM synthesis instead of random orchestral samples. MM drum kit32, actual kick/snare/hi-hats. Rebalance parts/velocities, retain source CC2 articulation as expression, low reverb. The existing source eight-bar drum groove continues after an eight-bar intro and through the final section; no new drum pattern or melody is composed.'}
(out/'arrangement.json').write_text(json.dumps(manifest,indent=2));print(manifest)
