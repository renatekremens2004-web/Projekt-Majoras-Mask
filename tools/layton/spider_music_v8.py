from pathlib import Path
import sys,json,re,struct,subprocess,argparse
import mido,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent));from reader import *
from build_native import Builder
ap=argparse.ArgumentParser(description='Rearrange only the ending of Spider Dance V7, using original source voices and MM samples.')
ap.add_argument('v7_midi',type=Path);ap.add_argument('source_midi',type=Path);ap.add_argument('current_rom',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--seq64',required=True)
args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
base=mido.MidiFile(args.v7_midi);source=mido.MidiFile(args.source_midi);TPS=480/.285714;A=round(120*TPS);last=max(sum(e.time for e in t)for t in base.tracks)

def notes(tr):
 t=0;q={};ns=[]
 for e in tr:
  t+=e.time
  if e.type=='note_on'and e.velocity:q.setdefault((e.channel,e.note),[]).append((t,e.velocity))
  elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
   qq=q.get((e.channel,e.note),[])
   if qq:
    a,v=qq.pop(0);ns.append((a,t,e.note,v))
 return ns
lead=[(a,z)for a,z,k,v in notes(source.tracks[29])];points=[(120,.9),(123.4286,1),(128,.84),(132.5714,1.04),(137.1429,.9),(141.7143,1.12),(146.2857,1),(150.8571,.86),(155.4286,1.08),(160,.97),(162.2857,.73),(164.5714,1.04),(169.1429,.94),(173.7143,1.07),(178.2857,.9),(182.8571,1.1),(187.4286,1.01),(192,1.12),(196.5714,1.17),(200,1),(201.1427,1)]
def curve(t):return float(np.interp(t/TPS,*zip(*points)))
def active(t):return any(a<=t<z for a,z in lead)
config={0:(15,46,90),2:(10,30,40),4:(3,30,72),7:(13,34,48),9:(7,36,82),12:(11,32,38),16:(0,0,64),17:(15,42,66),19:(1,39,88),20:(1,59,38),27:(1,40,92),29:(14,101,64),32:(13,42,78),26:(127,83,64),33:(1,82,64),30:(13,49,82)}
new=mido.MidiFile(ticks_per_beat=480);new.tracks.append(base.tracks[0].copy());counts={}
basspool=[(a,z,k-(12 if j==31 else 0),v)for j in (28,31,33)for a,z,k,v in notes(source.tracks[j])if a>=A];bass=[];end=-1
for a,z,k,v in sorted(basspool,key=lambda x:(x[0],x[2])):
 if a<end:continue
 bass.append((a,z,k,min(117,round(v*.6+53))));end=z
for tr in base.tracks[1:]:
 ch=next(e.channel for e in tr if not e.is_meta);part=33 if ch==14 else 30 if ch==15 else int(tr.name.rsplit(' ',1)[1]);program,volume,pan=config[part];ev=[];t=0
 for e in tr:
  t+=e.time
  if t<A and e.type not in('note_on','note_off','end_of_track'):ev.append((t,0,e))
 for a,z,k,v in notes(tr):
  if a<A:ev.extend([(a,2,mido.Message('note_on',channel=ch,note=k,velocity=v)),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))])
 # Original source bass and second strings are restored throughout the ending.
 ns=bass if ch==14 else [x for x in notes(source.tracks[30])if x[0]>=A]if ch==15 else [x for x in notes(tr)if x[0]>=A]
 # V7 already lowered some piccolo notes. Take original source pitches for a consistent octave in the ending.
 if part in(0,17,29):ns=[x for x in notes(source.tracks[part])if x[0]>=A]
 if ch==9:
  ev.append((A,0,mido.Message('control_change',channel=ch,control=0,value=1)));dr=[];dm={35:31,36:31,37:41,38:41,42:44,43:27,45:29,46:37,47:30,49:59,51:37,52:44,54:44,57:44,81:44,84:44}
  for j in(23,24,25,26):
   for a,z,k,v in notes(source.tracks[j]):
    if a<A or k not in dm:continue
    key=dm[k];vel=round(v*(1.06 if j==26 else .7))
    if k==52:vel=round(v*.8)
    if k==57 and v>=96 and a%1920<90:key=59
    dr.append((a,z,key,min(114,vel)))
  ns=[];ends=[];seen=set()
  for a,z,k,v in sorted(dr,key=lambda x:(x[0],0 if x[2]in(31,41)else 1,-x[3])):
   ends=[e for e in ends if e>a]
   if len(ends)>=3 or(a,k)in seen:continue
   ends.append(z);seen.add((a,k));ns.append((a,z,k,v))
 ev.extend([(A,1,mido.Message('program_change',channel=ch,program=program)),(A,1,mido.Message('control_change',channel=ch,control=10,value=pan)),(A,1,mido.Message('control_change',channel=ch,control=91,value=18 if ch not in(14,9)else 0))])
 for tick in range(A,last+1,240):
  level=volume*curve(tick)
  if part==0 and not active(tick):level=91*curve(tick)
  if part==20 and (137<=tick/TPS<146 or 155<=tick/TPS<164):level*=.68
  ev.append((tick,1,mido.Message('control_change',channel=ch,control=7,value=max(0,min(118,round(level))))))
 for a,z,k,v in ns:
  if part in(0,17):k-=12
  if part==0 and not active(a):v=max(102,v)
  if part==17:v=max(70,v)
  if part==29:v=min(122,round(v*1.04)+(4 if a%1920<80 else 0))
  ev.extend([(a,2,mido.Message('note_on',channel=ch,note=k,velocity=v)),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))])
 result=mido.MidiTrack();prev=0
 for t,o,e in sorted(ev,key=lambda x:(x[0],x[1])):result.append(e.copy(time=t-prev));prev=t
 result.append(mido.MetaMessage('end_of_track',time=max(0,last-prev)));new.tracks.append(result);counts[part]=len(ns)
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
x=[r for r in snapshots(base)if r[0]<A];y=[r for r in snapshots(new)if r[0]<A];assert x==y
new.save(out/'Spider-Dance-MM-V8.mid');seq64=args.seq64;p=out/'Spider-Dance-MM-V8'
subprocess.run([seq64,'--in='+str(p.with_suffix('.mid')),'--out='+str(p.with_suffix('.mus')),'--abi=zelda','--dialect=communitymusic','--smartloop=true','--mastervol=72','--usecalls=false'],check=True,stdout=(out/'convert.log').open('w'))
s=p.with_suffix('.mus').read_text();match=re.search(r'(start_chn14:\n)(.*?)(?=^\w+:)',s,re.S|re.M);assert match;body=re.sub(r'instr 0\b','instr 129',match[2]);body=re.sub(r'instr 1\b','instr 130',body);s=s[:match.start(2)]+body+s[match.end(2):];p.with_suffix('.mus').write_text(s.rstrip()+'\n')
subprocess.run([seq64,'--in='+str(p.with_suffix('.mus')),'--out='+str(p.with_suffix('.aseq')),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=(out/'assemble.log').open('w'))
b=Builder(args.current_rom.read_bytes());seq=p.with_suffix('.aseq').read_bytes();place(b,1585,seq+bytes(-len(seq)%16),compress=False);struct.pack_into('>2I',b.code,0x132ef0+104*16,b.r.entries[1585][2]-b.r.entries[4][2],len(seq));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'test.z64').write_bytes(b.r.data)
for j in range(2,128):
 if j!=104:struct.pack_into('>2I',b.code,0x132ef0+j*16,0x3f470,16)
struct.pack_into('>2I',b.code,0x801a6bbc-0x800a5fe0,0x03e00008,0);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'audition.z64').write_bytes(b.r.data)
(out/'changes.json').write_text(json.dumps({'base':'V7','rearrangedFromSeconds':120,'unchangedMusicalNoteEventsBefore120':len(x),'musicMasterVolumeBefore':90,'musicMasterVolumeNow':72,'exportGainDb':0,'sourceBassParts':[28,31,33],'sourceCountermelodyPart':30,'originalNotesUsed':True,'tailSourceNoteCounts':counts,'phrasePoints':points},indent=2));print('Preserved first120:',len(x),'notes; tail',counts)
