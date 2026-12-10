from pathlib import Path
import sys,struct,json,re,subprocess,hashlib,collections
import mido
sys.path.insert(0,str(Path(__file__).resolve().parent));from reader import *
from build_native import Builder
import argparse
ap=argparse.ArgumentParser();ap.add_argument('first_midi',type=Path);ap.add_argument('source_midi',type=Path);ap.add_argument('current_rom',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--seq64',required=True);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True);base=mido.MidiFile(args.first_midi);source=mido.MidiFile(args.source_midi)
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
# Phrase crests follow the score's bar boundaries, with breathing room between answers.
POINTS=[(0,.96),(2.2857,1.02),(4.5714,.86),(6.8571,1.05),(7.7,.98),(15.15,.84),(18.2857,.74),(22.8571,1.08),(25.7,1.0),(52.15,.73),(54.7,.98),(73.15,.88),(77.7143,1.0),(82.2857,.79),(86.8571,1.06),(91.4286,.80),(96,1.02),(100.5714,.88),(105.1429,1.14),(109.7143,1.03),(114.2857,.82),(118.8571,1.02),(123.4286,.87),(128,1.08),(132.5714,.85),(137.1429,1.1),(141.7143,1.17),(145.7,1.02),(162.15,.82),(163.7,1.05)]
def shape(t):
 sec=t/TPS
 for (a,x),(z,y)in zip(POINTS,POINTS[1:]):
  if a<=sec<=z:return x+(y-x)*(sec-a)/(z-a)
 return POINTS[-1][1]
lead_ranges=[(a,z)for a,z,k,v in notes(source.tracks[29])]
def main_active(t):return any(a<=t<z for a,z in lead_ranges)
def phrasevol(part,t):
 nominal={0:43,2:40,4:46,7:42,9:42,12:38,16:0,17:48,19:40,20:62,27:38,29:88,32:43,26:86,31:65,33:76,30:54}[part]
 if part==0 and not main_active(t):nominal=90
 if part==19 and 91.4285<=t/TPS<110:nominal=65
 return max(0,min(118,round(nominal*shape(t))))
def write_track(label,ch,ev):
 tr=mido.MidiTrack();tr.append(mido.MetaMessage('track_name',name=label));prev=0
 for tick,order,e in sorted(ev,key=lambda x:(x[0],x[1])):tr.append(e.copy(time=tick-prev));prev=tick
 tr.append(mido.MetaMessage('end_of_track',time=last-prev));return tr
new=mido.MidiFile(ticks_per_beat=480);new.tracks.append(base.tracks[0].copy());counts={}
for track in base.tracks[1:]:
 part=int(track.name.rsplit(' ',1)[1]);ch=next(e.channel for e in track if not e.is_meta);program=next(e.program for e in track if e.type=='program_change');vol=next(e.value for e in track if e.type=='control_change'and e.control==7);ev=[];t=0
 for e in track:
  t+=e.time
  if e.type in('note_on','note_off','end_of_track'):continue
  ev.append((t,0,e))
 for a,z in windows:
  prog=2 if part==29 else 15 if part==0 else program
  if part==26:ev.append((a,0,mido.Message('control_change',channel=ch,control=0,value=1)))
  ev.extend([(a,1,mido.Message('program_change',channel=ch,program=prog)),(a,1,mido.Message('control_change',channel=ch,control=7,value=phrasevol(part,a)))])
  for tick in range(a+240,z,240):ev.append((tick,1,mido.Message('control_change',channel=ch,control=7,value=phrasevol(part,tick))))
  if part==26:ev.append((z,0,mido.Message('control_change',channel=ch,control=0,value=0)))
  ev.extend([(z,1,mido.Message('program_change',channel=ch,program=program)),(z,1,mido.Message('control_change',channel=ch,control=7,value=vol))])
 raw=notes(track)
 if part==26:
  # Keep the original kit and notes in good sections. Use the source's actual kick/snare/hat/crash parts in weak sections.
  raw=[x for x in raw if not weak(x[0])];dm={35:31,36:31,37:41,38:41,42:44,43:27,45:29,46:37,47:30,49:59,51:58,52:59,54:44,57:59,81:44,84:44};dr=[]
  for j in (23,24,25,26):
   for a,z,k,v in notes(source.tracks[j]):
    if weak(a)and k in dm:
     end=next(end for start,end in windows if start<=a<end);dr.append((a,min(z,end),dm[k],min(116,round(v*(.68 if j!=26 else 1.12)))))
  # Deduplicate simultaneous hats; prioritize kick and snare inside the native three-layer drum budget.
  chosen=[];ends=[];seen=set()
  for a,z,k,v in sorted(dr,key=lambda x:(x[0],0 if x[2]in(31,41)else 1,-x[3])):
   ends=[e for e in ends if e>a]
   if len(ends)>=3 or (a,k)in seen:continue
   seen.add((a,k));ends.append(z);chosen.append((a,z,k,v))
  raw+=chosen;counts['sourceDrumNotesInWeakSections']=len(chosen)
 for a,z,k,v in raw:
  edited=weak(a)
  if edited and part==29:
   # Keep the source dynamic contour, unlike V5's flat velocity floor.
   v=min(122,round(v*1.08)+(5 if a%1920<80 else 0))
  if edited and part==0:
   k-=12
   if not main_active(a):v=max(104,v)
  if edited and part==17:v=max(74,v)
  ev.extend([(a,2,mido.Message('note_on',channel=ch,note=k,velocity=v)),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))])
 new.tracks.append(write_track(track.name,ch,ev))
# Recover the real left-hand piano bass, including the missing 1:13 opening figure.
pool=[(a,z,k-(12 if j==31 else 0),v,j)for j in(28,31,33)for a,z,k,v in notes(source.tracks[j])if weak(a)];bass=[];end=-1
pool += [(a,z,k-36,v,19)for a,z,k,v in notes(source.tracks[19])if 91.4285<=a/TPS<109.7144 and weak(a)]
for a,z,k,v,j in sorted(pool,key=lambda x:(x[0],x[2])):
 if a<end:continue
 stop=next(stop for start,stop in windows if start<=a<stop);z=min(z,stop);bass.append((a,z,k,min(115,round(v*.6+52)),j));end=z
for ch,part,prog,pan,raw in [(14,33,0,64,[x[:4]for x in bass]),(15,30,14,84,[x for x in notes(source.tracks[30])if weak(x[0])])]:
 ev=[(0,0,mido.Message('program_change',channel=ch,program=prog)),(0,0,mido.Message('control_change',channel=ch,control=7,value=0)),(0,0,mido.Message('control_change',channel=ch,control=10,value=pan)),(0,0,mido.Message('control_change',channel=ch,control=91,value=12 if ch==15 else 0))]
 for a,z in windows:
  for tick in range(a,z,240):ev.append((tick,1,mido.Message('control_change',channel=ch,control=7,value=phrasevol(part,tick))))
  ev.append((z,1,mido.Message('control_change',channel=ch,control=7,value=0)))
 for a,z,k,v in raw:
  stop=next(stop for start,stop in windows if start<=a<stop);z=min(z,stop);ev.extend([(a,2,mido.Message('note_on',channel=ch,note=k,velocity=v)),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))])
 
 if ch==15:
  occupied=[(a,z)for a,z,k,v in raw]
  for a,z,k,v in notes(source.tracks[3]):
   if weak(a)and 100.571<=a/TPS<109.7144 and not any(x<=a<y for x,y in occupied):
    stop=next(stop for start,stop in windows if start<=a<stop);z=min(z,stop);ev.extend([(a,2,mido.Message('note_on',channel=ch,note=k,velocity=max(90,v))),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))]);counts['originalOboeAnswerNotes']=counts.get('originalOboeAnswerNotes',0)+1
 new.tracks.append(write_track('Recovered original piano bass'if ch==14 else'Recovered second strings30',ch,ev));counts['bassNotes'if ch==14 else'countermelodyNotes']=len(raw)
new.save(out/'Spider-Dance-MM-V6.mid')
# Compare effective musical settings in all preserved passages.
def events(m):
 result=[]
 for track in m.tracks:
  t=0;prog=0;cc={7:100,10:64,91:0};bank=0;pending={}
  for e in track:
   t+=e.time
   if e.type=='program_change':prog=e.program
   elif e.type=='control_change':
    if e.control==0:bank=e.value
    elif e.control in (7,10,91):cc[e.control]=e.value
   elif e.type=='note_on'and e.velocity:pending.setdefault((e.channel,e.note),[]).append((t,e.velocity,prog,tuple(sorted(cc.items())),bank))
   elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
    q=pending.get((e.channel,e.note),[])
    if q:
     a,v,p,c,b=q.pop(0);result.append((a,t,e.channel,e.note,v,p,c,b))
 return sorted(result)
original=events(base);edited=events(new);protected=[(8,15),(26,52),(55,73),(146,162),(164,201.15)];report=[]
for a,z in protected:
 aa,zz=round(a*TPS),round(z*TPS);x=[n for n in original if aa<=n[0]<zz];y=[n for n in edited if aa<=n[0]<zz];assert x==y,(a,z);report.append(dict(start=a,end=z,identicalNoteEvents=len(x),allSoundSettingsIdentical=True))
ev=[]
for tr in new.tracks:
 t=0
 for e in tr:
  t+=e.time
  if e.type in('note_on','note_off'):ev.append((t,1 if e.type=='note_on'and e.velocity else -1))
n=peak=0
for t,d in sorted(ev):n+=d;peak=max(peak,n)
assert n==0
seq64=args.seq64;p=out/'Spider-Dance-MM-V6'
subprocess.run([seq64,'--in='+str(p.with_suffix('.mid')),'--out='+str(p.with_suffix('.mus')),'--abi=zelda','--dialect=communitymusic','--smartloop=true','--mastervol=90','--usecalls=false'],check=True,stdout=(out/'convert.log').open('w'))
s=p.with_suffix('.mus').read_text();match=re.search(r'(start_chn14:\n)(.*?)(?=^\w+:)',s,re.S|re.M);assert match;s=s[:match.start(2)]+re.sub(r'instr \d+','instr 129',match[2])+s[match.end(2):];p.with_suffix('.mus').write_text(s);assert 'bank 'in s,'Expected native drum bank switches'
subprocess.run([seq64,'--in='+str(p.with_suffix('.mus')),'--out='+str(p.with_suffix('.aseq')),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=(out/'assemble.log').open('w'))
b=Builder(args.current_rom.read_bytes());sequence=p.with_suffix('.aseq').read_bytes();place(b,1585,sequence+bytes(-len(sequence)%16),compress=False);struct.pack_into('>2I',b.code,0x132ef0+104*16,b.r.entries[1585][2]-b.r.entries[4][2],len(sequence))
# Verified padding AFTER the last font-list entry, BEFORE the sequence-table header.
fontbase=0x132cd0;at=0x132ed4;assert b.code[at:at+3]==bytes(3)
for j in range(128):
 off=struct.unpack_from('>H',b.code,fontbase+j*2)[0];start=fontbase+off;end=start+1+b.code[start];assert end<=at or start>=at+3
b.code[at:at+3]=bytes([2,32,3]);struct.pack_into('>H',b.code,fontbase+104*2,at-fontbase)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'test.z64').write_bytes(b.r.data)
for j in range(2,128):
 if j!=104:struct.pack_into('>2I',b.code,0x132ef0+j*16,0x3f470,16)
struct.pack_into('>2I',b.code,0x801a6bbc-0x800a5fe0,0x03e00008,0);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'audition.z64').write_bytes(b.r.data)
manifest={'baseline':'First MM arrangement in all protected passages','editedWindowsSeconds':BAD,'protectedSections':report,'fonts':[3,32],'allOriginalFontMetadataAndSamplesUnchanged':True,'nativeMasterVolumeUnchanged':90,'maxSimultaneousMIDINotes':peak,'phraseEnvelopePoints':POINTS,'recoveredBassSourceParts':[28,31,33],'recoveredCountermelodySourcePart':30,'newlyComposedMelodyNotes':0,'arpeggioOctaveBassSource19Seconds':[91.4286,109.7143],**counts};(out/'arrangement.json').write_text(json.dumps(manifest,indent=2));print(manifest)
