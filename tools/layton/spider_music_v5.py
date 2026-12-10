from pathlib import Path
import sys,struct,json,re,subprocess,hashlib
import mido
sys.path.insert(0,str(Path(__file__).resolve().parent));from reader import *
from build_native import Builder
import argparse
ap=argparse.ArgumentParser();ap.add_argument('first_midi',type=Path);ap.add_argument('source_midi',type=Path);ap.add_argument('current_rom',type=Path);ap.add_argument('first_baseline_rom',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--seq64',required=True);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True);base=mido.MidiFile(args.first_midi);source=mido.MidiFile(args.source_midi)
TPS=480/.285714;BAD=[(0,8),(15,26),(52,55),(73,146),(162,164)];windows=[(round((a+.15 if a else 0)*TPS),round((z-.3)*TPS))for a,z in BAD];last=max(sum(e.time for e in t)for t in base.tracks)
def weak(t):return any(a<=t<z for a,z in windows)
def notes(track):
 t=0;pending={};result=[]
 for e in track:
  t+=e.time
  if e.type=='note_on'and e.velocity:pending.setdefault((e.channel,e.note),[]).append((t,e.velocity))
  elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
   q=pending.get((e.channel,e.note),[])
   if q:
    a,v=q.pop(0);result.append((a,t,e.note,v))
 return result
new=mido.MidiFile(ticks_per_beat=480);new.tracks.append(base.tracks[0].copy());changes=[]
for track in base.tracks[1:]:
 part=int(track.name.rsplit(' ',1)[1]);ch=next(e.channel for e in track if not e.is_meta);program=next(e.program for e in track if e.type=='program_change');vol=next(e.value for e in track if e.type=='control_change'and e.control==7);ev=[];t=0
 # Keep the entire first arrangement; only change the explicitly poor windows.
 for e in track:
  t+=e.time
  if e.type in('note_on','note_off','end_of_track'):continue
  ev.append((t,0,e))
 badvol=118 if part==29 else 0 if part==16 else 55 if part==0 else round(vol*.8)if part!=26 else vol
 badvol=round(badvol*.75) if part!=26 else badvol
 badprogram=2 if part==29 else 15 if part==0 else program
 for a,z in windows:
  for tick,p,v in [(a,badprogram,badvol),(z,program,vol)]:
   ev.append((tick,1,mido.Message('program_change',channel=ch,program=p)));ev.append((tick,1,mido.Message('control_change',channel=ch,control=7,value=v)))
 for a,z,k,v in notes(track):
  edited=weak(a)and weak(max(a,z-1))
  if edited and part==29:v=max(105,v)
  if edited and part==0:k-=12
  ev.extend([(a,2,mido.Message('note_on',channel=ch,note=k,velocity=v)),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))])
 tr=mido.MidiTrack();prev=0
 for tick,order,e in sorted(ev,key=lambda x:(x[0],x[1])):tr.append(e.copy(time=tick-prev));prev=tick
 tr.append(mido.MetaMessage('end_of_track',time=last-prev));new.tracks.append(tr)
# Existing bass figure only, bounded to bad passages; silence in every preserved passage.
pool=[(a,z,k-(12 if j==31 else 0),v)for j in(31,33)for a,z,k,v in notes(source.tracks[j])if weak(a)];bass=[];end=-1
for a,z,k,v in sorted(pool,key=lambda x:(x[0],x[2])):
 if a<end:continue
 stop=next(stop for start,stop in windows if start<=a<stop);z=min(z,stop);bass.append((a,z,k,max(96,v)));end=z
tr=mido.MidiTrack();tr.append(mido.MetaMessage('track_name',name='Bass only in explicitly weak windows'));tr.extend([mido.Message('program_change',channel=14,program=0),mido.Message('control_change',channel=14,control=7,value=78),mido.Message('control_change',channel=14,control=10,value=64),mido.Message('control_change',channel=14,control=91,value=0)]);ev=[]
for a,z,k,v in bass:ev.extend([(a,1,k,v),(z,0,k,0)])
prev=0
for tick,on,k,v in sorted(ev):tr.append(mido.Message('note_on'if on else'note_off',channel=14,note=k,velocity=v,time=tick-prev));prev=tick
tr.append(mido.MetaMessage('end_of_track',time=last-prev));new.tracks.append(tr);new.save(out/'Spider-Dance-MM-V5.mid')
# Compare effective note sound settings, not just unchanged pitches.
def events(m):
 result=[]
 for track in m.tracks:
  t=0;prog=0;cc={7:100,10:64,91:0};pending={}
  for e in track:
   t+=e.time
   if e.type=='program_change':prog=e.program
   elif e.type=='control_change':cc[e.control]=e.value
   elif e.type=='note_on'and e.velocity:pending.setdefault((e.channel,e.note),[]).append((t,e.velocity,prog,tuple(sorted(cc.items()))))
   elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
    q=pending.get((e.channel,e.note),[])
    if q:
     a,v,p,c=q.pop(0);result.append((a,t,e.channel,e.note,v,p,c))
 return sorted(result)
original=events(base);edited=events(new);protected=[(8,15),(26,52),(55,73),(146,162),(164,201.15)];report=[]
for a,z in protected:
 aa,zz=round(a*TPS),round(z*TPS);x=[n for n in original if aa<=n[0]<zz];y=[n for n in edited if aa<=n[0]<zz];assert x==y,(a,z);report.append(dict(start=a,end=z,identicalNoteEvents=len(x),pitchesDurationsVelocitiesProgramsVolumePanReverbIdentical=True))
seq64=args.seq64;p=out/'Spider-Dance-MM-V5'
subprocess.run([seq64,'--in='+str(p.with_suffix('.mid')),'--out='+str(p.with_suffix('.mus')),'--abi=zelda','--dialect=communitymusic','--smartloop=true','--mastervol=90','--usecalls=false'],check=True,stdout=(out/'convert.log').open('w'))
s=p.with_suffix('.mus').read_text();match=re.search(r'(start_chn14:\n)(.*?)(?=^\w+:)',s,re.S|re.M);assert match;s=s[:match.start(2)]+re.sub(r'instr \d+','instr 130',match[2])+s[match.end(2):];p.with_suffix('.mus').write_text(s)
subprocess.run([seq64,'--in='+str(p.with_suffix('.mus')),'--out='+str(p.with_suffix('.aseq')),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=(out/'assemble.log').open('w'))
b=Builder(args.current_rom.read_bytes());baseline=Builder(args.first_baseline_rom.read_bytes());sequence=p.with_suffix('.aseq').read_bytes();place(b,1585,sequence+bytes(-len(sequence)%16),compress=False);struct.pack_into('>2I',b.code,0x132ef0+104*16,b.r.entries[1585][2]-b.r.entries[4][2],len(sequence));fp=0x132cd0+struct.unpack_from('>H',b.code,0x132cd0+104*2)[0];b.code[fp+1]=3;b.code[0x132a40+32*16:0x132a40+33*16]=baseline.code[0x132a40+32*16:0x132a40+33*16];place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'test.z64').write_bytes(b.r.data)
for j in range(2,128):
 if j!=104:struct.pack_into('>2I',b.code,0x132ef0+j*16,0x3f470,16)
struct.pack_into('>2I',b.code,0x801a6bbc-0x800a5fe0,0x03e00008,0);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'audition.z64').write_bytes(b.r.data)
(out/'preserved-sections.json').write_text(json.dumps({'baseline':'First MM arrangement, not V3/V4','editedWindowsSeconds':BAD,'protectedSections':report,'sameOriginalMMFont3':True,'nativeMasterVolumeUnchanged':90,'bassOnlyInBadSections':True},indent=2));print(report)
