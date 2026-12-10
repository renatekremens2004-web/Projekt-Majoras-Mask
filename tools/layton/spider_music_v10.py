"""Score-aware MM orchestration; preserve approved passages, recover real handoffs."""
from pathlib import Path
import sys,json,re,struct,subprocess,argparse
import mido,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reader import *
from build_native import Builder
ap=argparse.ArgumentParser(description='Correct actual MM instrument assignments and recover original score roles.')
ap.add_argument('v8_midi',type=Path);ap.add_argument('source_midi',type=Path);ap.add_argument('current_rom',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--seq64',required=True)
args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True);base=mido.MidiFile(args.v8_midi);source=mido.MidiFile(args.source_midi)

TPS=480/.285714;last=max(sum(e.time for e in t)for t in base.tracks);protected=[(round(a*TPS),round(z*TPS))for a,z in[(36,52),(55,73)]]
def keep(t):return any(a<=t<z for a,z in protected)
def overlaps(a,z):return any(a<y and z>x for x,y in protected)
def notes(tr):
 t=0;q={};r=[]
 for e in tr:
  t+=e.time
  if e.type=='note_on'and e.velocity:q.setdefault((e.channel,e.note),[]).append((t,e.velocity))
  elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
   x=q.get((e.channel,e.note),[])
   if x:
    a,v=x.pop(0);r.append((a,t,e.note,v))
 return r
ns={j:notes(tr)for j,tr in enumerate(source.tracks)}
def active(j,t):return any(a<=t<z for a,z,k,v in ns[j])
def state(tr,tick):
 s={('program_change',0):0,('control_change',0):0,('control_change',7):100,('control_change',10):64,('control_change',91):0,('control_change',9):3};t=0
 for e in tr:
  t+=e.time
  if t>tick:break
  if e.type=='program_change':s[('program_change',0)]=e.program
  if e.type=='control_change':s[('control_change',e.control)]=e.value
 return s
# channel: original score part, native MM program, nominal level, pan, octave displacement
cfg={0:(0,0,54,78,-12),1:(10,13,51,58,0),2:(3,11,44,48,0),3:(7,10,37,42,0),4:(9,11,43,78,0),5:(5,13,34,84,0),6:(8,10,39,66,0),7:(17,8,35,86,-12),8:(19,13,61,38,0),10:(20,15,85,58,0),11:(18,15,44,91,-12),12:(29,10,100,64,0),13:(32,11,48,70,0),14:(33,0,76,64,0),15:(30,11,64,42,0)}
# Dynamic accents follow score phrases, without the old global dip at 2:42.
points=[(0,.98),(4.57,1.05),(8,1),(73.14,.99),(82.28,1.06),(91.42,1),(100.57,1.05),(109.71,1.09),(118.85,.99),(128,1.07),(137.14,1.03),(146.28,1.05),(150.85,1.01),(155.42,1.09),(160,1.12),(162.28,1.08),(164.57,1.12),(173.71,1.02),(182.85,1.08),(192,1.03),(196.57,1.13),(201.14,1.03)]
def doubled(t):return any(a<=t/TPS<z for a,z in [(0,8),(18,26),(73,91)])
def setting(ch,t):
 if ch==9:return 127,79,64,0,3,1
 j,pg,level,pan,octave=cfg[ch];sec=t/TPS;pri=2
 if ch==12:pri=4
 if ch==1 and doubled(t):level=74;pri=4
 if ch==14:pri=3
 if j==0:
  if not active(29,t):level=99;pri=4
  if 155.42<=sec<162.29:level=76;pri=3
 if j==3 and not active(29,t)and not active(0,t)and not active(8,t):level=92;pri=4
 if j==8 and 162.28<=sec<164.58:level=117;pri=4
 if j==9 and 162.28<=sec<164.58:pg=13;level=91;pri=3
 if j==10 and 162.28<=sec<164.58:level=73;pri=3
 if j==19 and 91.42<=sec<109.72:level=83;pri=3
 if j==20 and sec<8:level=87
 if j==17 and 155.42<=sec<162.29:level=54;pri=3
 if j==18 and 146.28<=sec<155.43:level=57;pri=3
 shape=float(np.interp(sec,*zip(*points)));return pg,min(118,round(level*shape)),pan,10 if ch not in(14,9)else 0,pri,0
bass=[];end=-1
for a,z,k,v in sorted([(a,z,k-(12 if j==31 else 0),v)for j in(28,31,33)for a,z,k,v in ns[j]],key=lambda x:(x[0],x[2])):
 if a<end:continue
 bass.append((a,z,k,min(118,round(v*.5+59))));end=z
# Drum translations use the original score, avoiding long repeated crash samples.
dm={35:31,36:31,37:41,38:41,42:44,43:27,45:29,46:37,47:30,49:59,51:44,52:44,54:44,57:44,81:44,84:44};dr=[]
for j in(23,24,25,26):
 for a,z,k,v in ns[j]:
  if k not in dm:continue
  kk=dm[k];vel=round(v*(1.04 if j==26 else .65))
  if k in(49,57)and not(v>=96 and a%1920<90):kk=44;vel=round(v*.67)
  if kk==44:z=min(z,a+round(.065*TPS))
  dr.append((a,z,kk,min(116,vel)))
# Merge overlapping equal drum keys. This avoids unmatched note-offs and lost hits.
merged=[]
for k in sorted({x[2]for x in dr}):
 cur=None
 for a,z,kk,v in sorted([x for x in dr if x[2]==k]):
  if cur and a<cur[1]:cur=(cur[0],max(z,cur[1]),k,max(v,cur[3]))
  else:
   if cur:merged.append(cur)
   cur=(a,z,k,v)
 if cur:merged.append(cur)
dr=[];ends=[]
for a,z,k,v in sorted(merged,key=lambda x:(x[0],0 if x[2]in(31,41)else 1,-x[3])):
 ends=[e for e in ends if e>a]
 if len(ends)>=3:continue
 dr.append((a,z,k,v));ends.append(z)
new=mido.MidiFile(ticks_per_beat=480);new.tracks.append(base.tracks[0].copy());counts={}
for tr in base.tracks[1:]:
 ch=next(e.channel for e in tr if not e.is_meta);ev=[];t=0
 for e in tr:
  t+=e.time
  if keep(t)and e.type in('program_change','control_change'):ev.append((t,1,e))
 for a,z,k,v in notes(tr):
  if keep(a):ev.extend([(a,3,mido.Message('note_on',channel=ch,note=k,velocity=v)),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))])
 # Restore every effective original control at each protected passage boundary.
 for a,z in protected:
  for(kind,n),v in state(tr,a).items():
   if kind=='program_change':e=mido.Message(kind,channel=ch,program=v)
   else:e=mido.Message(kind,channel=ch,control=n,value=v)
   ev.append((a,0,e))
 times=set(range(0,last+1,120))|{z for a,z in protected};prev=None
 for t in sorted(times):
  if keep(t):continue
  pg,level,pan,rev,pri,bank=setting(ch,t);values=(pg,level,pan,rev,pri,bank)
  # Emit all controls at exits; otherwise only changed controls.
  for i,v in enumerate(values):
   if prev is None or prev[i]!=v or t in {z for a,z in protected}:
    e=mido.Message('program_change',channel=ch,program=v)if i==0 else mido.Message('control_change',channel=ch,control=[None,7,10,91,9,0][i],value=v)
    ev.append((t,1,e))
  prev=values
 raw=dr if ch==9 else bass if ch==14 else ns[cfg[ch][0]]
 if ch==1:raw=[x for x in raw if not doubled(x[0])]+[x for x in ns[29]if doubled(x[0])]
 n=0
 for a,z,k,v in raw:
  if overlaps(a,z):continue
  if ch!=9:
   j,pg,vol,pan,octave=cfg[ch];k+=octave
   if j==29 and 137.14<=a/TPS<146.28:k-=12
   if j==0 and not active(29,a):v=min(122,max(104,v))
  if not 21<=k<=127:continue
  ev.extend([(a,3,mido.Message('note_on',channel=ch,note=k,velocity=v)),(z,-1,mido.Message('note_off',channel=ch,note=k,velocity=0))]);n+=1
 result=mido.MidiTrack();result.append(mido.MetaMessage('track_name',name='MM score role '+str(ch)+' source '+str('drums'if ch==9 else cfg[ch][0])));prev=0
 for t,o,e in sorted(ev,key=lambda x:(x[0],x[1])):result.append(e.copy(time=t-prev));prev=t
 result.append(mido.MetaMessage('end_of_track',time=max(0,last-prev)));new.tracks.append(result);counts[ch]=n
# Compare the actual effective pitch, duration, velocity and sound settings.
def snapshots(m):
 rows=[]
 for tr in m.tracks:
  t=0;pg=0;cc={7:100,10:64,91:0};bank=0;q={}
  for e in tr:
   t+=e.time
   if e.type=='program_change':pg=e.program
   elif e.type=='control_change':
    if e.control==0:bank=e.value
    elif e.control in cc:cc[e.control]=e.value
   elif e.type=='note_on'and e.velocity:q.setdefault((e.channel,e.note),[]).append((t,e.velocity,pg,tuple(sorted(cc.items())),bank))
   elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
    qq=q.get((e.channel,e.note),[])
    if qq:
     a,v,p,c,b=qq.pop(0);rows.append((a,t,e.channel,e.note,v,p,c,b))
 return sorted(rows)
x=[r for r in snapshots(base)if keep(r[0])];y=[r for r in snapshots(new)if keep(r[0])];assert x==y,(len(x),len(y),next(((a,b)for a,b in zip(x,y)if a!=b),None))
p=out/'Spider-Dance-MM-V10';new.save(p.with_suffix('.mid'));seq64=args.seq64
subprocess.run([seq64,'--in='+str(p.with_suffix('.mid')),'--out='+str(p.with_suffix('.mus')),'--abi=zelda','--dialect=communitymusic','--smartloop=true','--mastervol=72','--usecalls=false'],check=True,stdout=(out/'convert.log').open('w'))
s=p.with_suffix('.mus').read_text();match=re.search(r'(start_chn14:\n)(.*?)(?=^\w+:)',s,re.S|re.M);body=re.sub(r'instr 0\b','instr 129',match[2]);body=re.sub(r'instr 1\b','instr 130',body);s=s[:match.start(2)]+body+s[match.end(2):];p.with_suffix('.mus').write_text(s.rstrip()+'\n')
subprocess.run([seq64,'--in='+str(p.with_suffix('.mus')),'--out='+str(p.with_suffix('.aseq')),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=(out/'assemble.log').open('w'))
b=Builder(args.current_rom.read_bytes());seq=p.with_suffix('.aseq').read_bytes();place(b,1585,seq+bytes(-len(seq)%16),compress=False);struct.pack_into('>2I',b.code,0x132ef0+104*16,b.r.entries[1585][2]-b.r.entries[4][2],len(seq));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'test.z64').write_bytes(b.r.data)
for j in range(2,128):
 if j!=104:struct.pack_into('>2I',b.code,0x132ef0+j*16,0x3f470,16)
struct.pack_into('>2I',b.code,0x801a6bbc-0x800a5fe0,0x03e00008,0);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'audition.z64').write_bytes(b.r.data)
(out/'changes.json').write_text(json.dumps({'base':'V8, corrected actual MM sample identities','masterVolume':72,'protectedSeconds':[(a/TPS,z/TPS)for a,z in protected],'protectedNoteEventsIdentical':len(x),'sourceRoles':cfg,'newOrchestratedNotesOutsideProtected':counts,'originalHandoffAt162Seconds':[8,9,10],'noGlobalDipAt162':True,'melodyPianoDoublingSeconds':[(0,8),(18,26),(73,91)],'actualMMInstruments':{'0':'Flute','1':'Oboe','2':'Clarinet','3':'Bassoon','7':'Tuba','8':'Glockenspiel','10':'Strings','11':'Strings','12':'Harp/Pizzicato','13':'Harpsichord/Piano','14':'Harp','15':'Marimba'},'nativeNotePriority':'melody4,bass3,backing2,protected3'},indent=2));print('Protected',len(x),'native sequence',len(seq))
