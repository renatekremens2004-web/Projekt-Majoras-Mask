from pathlib import Path
import sys,json,re,struct,subprocess
import mido
sys.path.insert(0,str(Path(__file__).resolve().parent));from reader import *
from build_native import Builder
import argparse
ap=argparse.ArgumentParser();ap.add_argument('v6_midi',type=Path);ap.add_argument('current_rom',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--seq64',required=True);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True);base=mido.MidiFile(args.v6_midi);new=mido.MidiFile(ticks_per_beat=480);TPS=480/.285714;A=round(18*TPS);Z=round(25*TPS)
# Only note colors / mix and the repeated China-cymbal articulation inside the reported seven seconds.
for tr in base.tracks:
 clock=0;ev=[];ch=next((e.channel for e in tr if not e.is_meta),None);state={};atA={};atZ={};last=sum(e.time for e in tr)
 for e in tr:
  clock+=e.time
  if clock<=A:
   if e.type=='program_change':atA['program']=e.program
   if e.type=='control_change':atA[e.control]=e.value
  if clock<=Z:
   if e.type=='program_change':atZ['program']=e.program
   if e.type=='control_change':atZ[e.control]=e.value
  if e.type!='end_of_track':ev.append([clock,1,e])
 if ch is None:new.tracks.append(tr.copy());continue
 changes={12:(14,100),3:(13,31),15:(14,28),10:(1,65),14:(1,70)}
 if ch in changes:
  program,volume=changes[ch]
  ev=[(t,o,e)for t,o,e in ev if not(A<=t<Z and (e.type=='program_change'or(e.type=='control_change'and e.control==7)))]
  ev.extend([(A,0,mido.Message('program_change',channel=ch,program=program)),(A,0,mido.Message('control_change',channel=ch,control=7,value=volume)),(Z,0,mido.Message('program_change',channel=ch,program=atZ['program'])),(Z,0,mido.Message('control_change',channel=ch,control=7,value=atZ[7]))])
  # Gentle string rise following the existing phrase; no high reed crescendo.
  if ch==12:
   for tick in range(A+480,Z,480):ev.append((tick,0,mido.Message('control_change',channel=ch,control=7,value=round(94+10*(tick-A)/(Z-A)))))
 if ch==9:
  # Pair note-offs with the exact source note-on transformation.
  pending={};changed=[]
  for t,o,e in sorted(ev,key=lambda x:(x[0],x[1])):
   if e.type=='note_on'and e.velocity:
    k=e.note;v=e.velocity
    if A<=t<Z and k==59:
     if t/TPS<24.75:k=44;v=48
     else:v=70
    pending.setdefault(e.note,[]).append(k);e=e.copy(note=k,velocity=v)
   elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
    q=pending.get(e.note,[])
    if q:e=e.copy(note=q.pop(0))
   changed.append((t,o,e))
  ev=changed
 result=mido.MidiTrack();prev=0
 for t,o,e in sorted(ev,key=lambda x:(x[0],x[1])):result.append(e.copy(time=t-prev));prev=t
 result.append(mido.MetaMessage('end_of_track',time=last-prev));new.tracks.append(result)
new.save(out/'Spider-Dance-MM-V7.mid')
def snapshots(m):
 rows=[]
 for tr in m.tracks:
  t=0;prog=0;cc={7:100,10:64,91:0};bank=0;pending={}
  for e in tr:
   t+=e.time
   if e.type=='program_change':prog=e.program
   elif e.type=='control_change':
    if e.control==0:bank=e.value
    elif e.control in (7,10,91):cc[e.control]=e.value
   elif e.type=='note_on'and e.velocity:pending.setdefault((e.channel,e.note),[]).append((t,e.velocity,prog,tuple(sorted(cc.items())),bank))
   elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
    q=pending.get((e.channel,e.note),[])
    if q:
     a,v,p,c,b=q.pop(0);rows.append((a,t,e.channel,e.note,v,p,c,b))
 return sorted(rows)
x=[r for r in snapshots(base)if not A<=r[0]<Z];y=[r for r in snapshots(new)if not A<=r[0]<Z];assert x==y
p=out/'Spider-Dance-MM-V7';seq64=args.seq64
subprocess.run([seq64,'--in='+str(p.with_suffix('.mid')),'--out='+str(p.with_suffix('.mus')),'--abi=zelda','--dialect=communitymusic','--smartloop=true','--mastervol=90','--usecalls=false'],check=True,stdout=(out/'convert.log').open('w'))
s=p.with_suffix('.mus').read_text();match=re.search(r'(start_chn14:\n)(.*?)(?=^\w+:)',s,re.S|re.M);assert match;body=re.sub(r'instr 0\b','instr 129',match[2]);body=re.sub(r'instr 1\b','instr 130',body);s=s[:match.start(2)]+body+s[match.end(2):];p.with_suffix('.mus').write_text(s)
subprocess.run([seq64,'--in='+str(p.with_suffix('.mus')),'--out='+str(p.with_suffix('.aseq')),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=(out/'assemble.log').open('w'))
b=Builder(args.current_rom.read_bytes());seq=p.with_suffix('.aseq').read_bytes();place(b,1585,seq+bytes(-len(seq)%16),compress=False);struct.pack_into('>2I',b.code,0x132ef0+104*16,b.r.entries[1585][2]-b.r.entries[4][2],len(seq));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'test.z64').write_bytes(b.r.data)
for j in range(2,128):
 if j!=104:struct.pack_into('>2I',b.code,0x132ef0+j*16,0x3f470,16)
struct.pack_into('>2I',b.code,0x801a6bbc-0x800a5fe0,0x03e00008,0);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'audition.z64').write_bytes(b.r.data)
(out/'changes.json').write_text(json.dumps({'base':'V6','editedSeconds':[18,25],'unchangedOutsideNoteEvents':len(x),'outsidePitchesDurationsProgramsLevelsPanReverbBankIdentical':True,'changes':['Repeated crash replaced by short closed hat, final crash accent retained','Lead reed2 replaced by MM strings14','Counter strings softened, marimba pulse clearer','Low reed6 replaced by low strings13','Triangle bass129 replaced by sine130 only inside18–25'],'nativeMasterVolume':90},indent=2));print('Outside target unchanged:',len(x),'notes')
