"""Two stronger MM orchestrations; preserve all source notes and their timing.
Changes are native MM program choices and track balance, not master gain.
"""
import argparse,collections,hashlib,json
from pathlib import Path
import mido

CONFIGS={
 'A':{'description':'Brighter lead, sustained chord body, more fundamental in bass',
      'programs':[3,6,13,7,1,0,3],'volumes':[110,95,115,72,100,100,72]},
 'B':{'description':'Different lead and chord colours, sustained dark bass, percussive accents',
      'programs':[7,5,14,4,8,6,7],'volumes':[105,100,116,76,108,100,72]}
}
ROLES=['Hauptmelodie','Akkorde','Basslinie','Hohe Gegenstimme','Akzente','Begleitfigur','Vorhandene Echostimme']

def note_fingerprint(m):
 result=[]
 for i,track in enumerate(m.tracks):
  tick=0
  for e in track:
   tick+=e.time
   if e.type in ['note_on','note_off']:result.append((i,tick,e.type,e.channel,e.note,e.velocity))
 return result

def twice(m):
 for track in m.tracks:
  events=[];tick=0
  for msg in track:
   tick+=msg.time
   if msg.type!='end_of_track':events.append((tick,msg))
  combined=events+[(t+3072,msg)for t,msg in events if msg.type not in ['track_name','marker']];combined.sort(key=lambda x:x[0]);track.clear();prev=0
  for t,msg in combined:track.append(msg.copy(time=t-prev));prev=t
  track.append(mido.MetaMessage('end_of_track',time=6144-prev))
 return m

def main():
 ap=argparse.ArgumentParser();ap.add_argument('midi',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
 original=mido.MidiFile(args.midi);fingerprint=note_fingerprint(original);reports={}
 for label,config in CONFIGS.items():
  m=mido.MidiFile(args.midi);voices=[]
  for track in m.tracks:
   channel=next((x.channel for x in track if not x.is_meta),None)
   if channel is None:continue
   program=config['programs'][channel];volume=config['volumes'][channel];hadvolume=False
   for e in track:
    if e.type=='program_change':e.program=program
    elif e.type=='control_change'and e.control==7:e.value=volume;hadvolume=True
   if not hadvolume:track.insert(1,mido.Message('control_change',channel=channel,control=7,value=volume,time=0))
   voices.append({'channel':channel,'role':ROLES[channel],'native_mm_font':3,'native_mm_program':program,'track_volume':volume})
  path=args.output/f'Brundle-Labor-MM-Kraftvoll-{label}.mid';m.save(path);reopened=mido.MidiFile(path);assert note_fingerprint(reopened)==fingerprint
  assert len(reopened.tracks)==8 and abs(reopened.length-32)<1e-6
  on=sum(x.type=='note_on'and x.velocity>0 for t in reopened.tracks for x in t);off=sum(x.type=='note_off'for t in reopened.tracks for x in t);assert on==off==635
  m2=twice(mido.MidiFile(path));m2.save(args.output/f'Brundle-Labor-MM-Kraftvoll-{label}-Zwei-Loops.mid');assert abs(m2.length-64)<1e-6
  reports[label]={'description':config['description'],'voices':voices,'note_fingerprint_matches_original':True,'note_count':on,'note_off_count':off,'tempo_bpm':120,'loop_seconds':32,'loop_ticks':3072,'extra_notes_added':0,'transposition_changed':False,'midi_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 report={'source_midi_sha256':hashlib.sha256(args.midi.read_bytes()).hexdigest(),'sample_source':'Same original native MM PAL soundfont 3 as V1; no DS or external instrument samples','previous_voice_programs':[15,8,1,2,0,10,15],'changes':'Every voice receives a different native MM instrument, with explicit per-track balancing. Source pitches, velocities, timing, rests, loop and echo-note pattern are preserved.','auditions':'Both auditions target the same integrated loudness for comparison. No EQ, octave doubling or new percussion is added.','variants':reports,'native_room_integration':False}
 (args.output/'Kraftvoll-Instrumentzuordnung.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
