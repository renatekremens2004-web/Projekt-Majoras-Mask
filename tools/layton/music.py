"""Voice-budgeted native MM arrangement of the user-supplied Spider Dance MIDI."""
from pathlib import Path
import sys,json,hashlib
import mido
# Source part, native program, gain, pan, simultaneous-note limit.
PARTS=[(0,8,110,64,1),(2,10,65,44,2),(4,3,74,78,2),(7,6,60,52,1),
       (9,7,68,85,1),(12,11,64,40,2),(16,0,116,64,1),(17,15,76,52,1),
       (19,10,60,78,2),(20,1,95,62,3),(27,8,65,42,2),(29,14,65,80,2),(32,13,58,46,2)]
def arrange(source,out):
 original=mido.MidiFile(source);m=mido.MidiFile(ticks_per_beat=original.ticks_per_beat);meta=mido.MidiTrack();m.tracks.append(meta);events=[];last=0
 for track in original.tracks:
  t=0
  for msg in track:
   t+=msg.time
   if msg.type in('set_tempo','time_signature'):events.append((t,msg))
   last=max(last,t)
 uniq={ (t,msg.type,str(msg)):msg for t,msg in events};previous=0
 for (t,_,_),msg in sorted(uniq.items()):meta.append(msg.copy(time=t-previous));previous=t
 meta.append(mido.MetaMessage('end_of_track',time=max(0,last-previous)))
 report=[];channels=[c for c in range(16)if c!=9]
 def notes(track):
  t=0;pending={};result=[]
  for msg in track:
   t+=msg.time
   if msg.type=='note_on'and msg.velocity:pending.setdefault((msg.channel,msg.note),[]).append((t,msg.velocity))
   elif msg.type=='note_off'or(msg.type=='note_on'and not msg.velocity):
    queue=pending.get((msg.channel,msg.note),[])
    if queue:
     start,vel=queue.pop(0)
     if t>start:result.append((start,t,msg.note,vel))
  return sorted(result,key=lambda x:(x[0],-x[2]))
 def output(part,ch,program,volume,pan,limit,drum=False):
  raw=notes(original.tracks[part]);chosen=[];ends=[]
  for a,b,key,vel in raw:
   ends=[e for e in ends if e>a]
   if len(ends)>=limit:continue
   if drum:key={35:21,36:21,38:22,40:22,42:23,44:23,46:24,49:24,51:24}.get(key,25)
   if not 21<=key<=108:continue
   ends.append(b);chosen.append((a,b,key,vel))
  tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage('track_name',name=f'MM font3 source part {part}',time=0))
  tr.extend([mido.Message('program_change',channel=ch,program=program,time=0),mido.Message('control_change',channel=ch,control=7,value=volume,time=0),mido.Message('control_change',channel=ch,control=10,value=pan,time=0),mido.Message('control_change',channel=ch,control=91,value=35,time=0)])
  ev=[]
  for a,b,key,vel in chosen:ev.extend([(a,1,key,vel),(b,0,key,0)])
  previous=0
  for t,on,key,vel in sorted(ev):tr.append(mido.Message('note_on'if on else'note_off',channel=ch,note=key,velocity=vel,time=t-previous));previous=t
  tr.append(mido.MetaMessage('end_of_track',time=max(0,last-previous)))
  report.append(dict(sourcePart=part,nativeProgram=program,notes=len(chosen),sourceNotes=len(raw),maxVoices=limit,volume=volume))
 for ch,part in zip(channels,PARTS):output(part[0],ch,*part[1:])
 output(26,9,127,90,64,3,True);out.mkdir(parents=True,exist_ok=True);m.save(out/'Spider-Dance-MM.mid')
 manifest={'sourceSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'sourceSeconds':original.length,'arrangedSeconds':m.length,'parts':report,'perPartCapacity':sum(x['maxVoices']for x in report),'nativeFont':3,'sampleSource':'Existing original MM PAL music font 3; original laboratory stream program16 untouched','arrangement':'Existing source notes and durations; remove duplicate orchestra parts, retain melody, bass, countermelodies, keyboard figures and percussion. No added notes.'}
 ev=[]
 for tr in m.tracks:
  t=0
  for msg in tr:
   t+=msg.time
   if msg.type in('note_on','note_off'):ev.append((t,1 if msg.type=='note_on'and msg.velocity else -1))
 voices=peak=0
 for t,delta in sorted(ev):voices+=delta;peak=max(peak,voices)
 assert voices==0;manifest['maxSimultaneousNotes']=peak
 (out/'music.json').write_text(json.dumps(manifest,indent=2));print(manifest)
if __name__=='__main__':arrange(Path(sys.argv[1]),Path(sys.argv[2]))
