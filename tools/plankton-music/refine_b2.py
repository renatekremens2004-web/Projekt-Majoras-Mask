"""Conservative B2: two MM program changes and two small balance adjustments.
The accepted B MIDI is read-only. Source notes/controllers remain intact except
for the two explicitly listed program/volume choices. No pitch effects added.
"""
import argparse,hashlib,json
from pathlib import Path
import mido
from revoice_strong import twice,note_fingerprint

CHANGES={3:{'program_from':4,'program_to':2,'volume_from':76,'volume_to':85},5:{'program_from':6,'program_to':3,'volume_from':100,'volume_to':110}}

def canonical_without_changes(m):
 result=[]
 for i,track in enumerate(m.tracks):
  tick=0
  for e in track:
   tick+=e.time
   if not e.is_meta and e.channel in CHANGES:
    if e.type=='program_change'or(e.type=='control_change'and e.control==7):continue
   result.append((i,tick,str(e.copy(time=0))))
 return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument('accepted_b',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
 source_bytes=args.accepted_b.read_bytes();source_hash=hashlib.sha256(source_bytes).hexdigest();before=mido.MidiFile(args.accepted_b);m=mido.MidiFile(args.accepted_b);changed=[]
 for track in m.tracks:
  tick=0
  for e in track:
   tick+=e.time
   if e.is_meta or e.channel not in CHANGES:continue
   spec=CHANGES[e.channel]
   if e.type=='program_change':
    assert e.program==spec['program_from'];changed.append({'tick':tick,'channel':e.channel,'kind':'program','before':e.program,'after':spec['program_to']});e.program=spec['program_to']
   elif e.type=='control_change'and e.control==7:
    assert e.value==spec['volume_from'];changed.append({'tick':tick,'channel':e.channel,'kind':'track_volume','before':e.value,'after':spec['volume_to']});e.value=spec['volume_to']
 path=out/'Brundle-Labor-MM-B2.mid';m.save(path);check=mido.MidiFile(path)
 assert note_fingerprint(before)==note_fingerprint(check)
 assert canonical_without_changes(before)==canonical_without_changes(check)
 assert args.accepted_b.read_bytes()==source_bytes
 assert abs(check.length-32)<1e-6
 two=twice(mido.MidiFile(path));two_path=out/'Brundle-Labor-MM-B2-Zwei-Loops.mid';two.save(two_path);assert abs(two.length-64)<1e-6
 for f,mul in [(path,1),(two_path,2)]:
  q=mido.MidiFile(f);on=sum(e.type=='note_on'and e.velocity>0 for tr in q.tracks for e in tr);off=sum(e.type=='note_off'for tr in q.tracks for e in tr);assert on==off==635*mul
 report={'baseline':'User-preferred B, unchanged','source_b_sha256':source_hash,'b2_midi_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'native_mm_font':3,'changed_channels':CHANGES,'edits':changed,'every_note_on_and_off_matches_b':True,'all_other_events_and_absolute_times_match_b':True,'melody_bass_chords_intro_and_echo_preserved':True,'note_count_per_loop':635,'loop_ticks':3072,'loop_seconds':32,'tempo_bpm':120,'preview_loops':2,'added_notes':0,'note_lengths_changed':False,'pitch_bend_or_modulation_added':False,'samples_added':False,'native_game_integration':False}
 (out/'B2-Aenderungen-und-Pruefung.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
