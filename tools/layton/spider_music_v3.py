from pathlib import Path
import sys,struct,json,hashlib,subprocess
import mido
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/layton'));from reader import *
from build_native import Builder
OUT=None;SOURCE=None
# Preserve font32's complete original drum kit/instruments; append the first arrangement's exact melodic instruments.
def font(b):
 ab=bytes(b.r.read(3));code=b.code;blobs={};counts={}
 for f in (3,32):
  off,size=struct.unpack_from('>2I',code,0x132a40+f*16);blobs[f]=bytes(b.r.data[b.r.entries[3][2]+off:b.r.entries[3][2]+off+size]);counts[f]=struct.unpack_from('>H',code,0x132a40+f*16+12)[0]
 assert code[0x132a40+3*16+10]==code[0x132a40+32*16+10]==1
 originals=[0,1,3,6,7,8,10,11,13,14,15];mapping={p:16+j for j,p in enumerate(originals)};n=16+len(originals);nd=counts[32]&255
 data=bytearray((8+n*4+15)&~15);cache={}
 def add(x):
  at=(len(data)+15)&~15;data.extend(bytes(at-len(data)));data.extend(x);return at
 def obj(f,p,kind):
  if not p:return 0
  key=f,p,kind
  if key in cache:return cache[key]
  src=blobs[f]
  if kind=='env':
   end=p
   while True:
    d=struct.unpack_from('>h',src,end)[0];end+=4
    if d<0:break
   at=add(src[p:end]);cache[key]=at;return at
  if kind=='sample':
   bits,addr,lp,bp=struct.unpack_from('>4I',src,p);loopsize=48 if struct.unpack_from('>I',src,lp+8)[0] else 16
   lo=add(src[lp:lp+loopsize]);order,pred=struct.unpack_from('>2I',src,bp);bo=add(src[bp:bp+8+order*pred*16]);at=add(struct.pack('>4I',bits,addr,lo,bo));cache[key]=at;return at
  if kind=='instrument':
   x=bytearray(src[p:p+32]);struct.pack_into('>I',x,4,obj(f,struct.unpack_from('>I',x,4)[0],'env'))
   for pos in (8,16,24):struct.pack_into('>I',x,pos,obj(f,struct.unpack_from('>I',x,pos)[0],'sample'))
  elif kind=='drum':
   x=bytearray(src[p:p+16]);struct.pack_into('>I',x,4,obj(f,struct.unpack_from('>I',x,4)[0],'sample'));struct.pack_into('>I',x,12,obj(f,struct.unpack_from('>I',x,12)[0],'env'))
  else:raise ValueError(kind)
  at=add(x);cache[key]=at;return at
 for p in range(16):struct.pack_into('>I',data,8+p*4,obj(32,struct.unpack_from('>I',blobs[32],8+p*4)[0],'instrument'))
 for p,new in mapping.items():struct.pack_into('>I',data,8+new*4,obj(3,struct.unpack_from('>I',blobs[3],8+p*4)[0],'instrument'))
 dp=struct.unpack_from('>I',blobs[32])[0];drums=[obj(32,struct.unpack_from('>I',blobs[32],dp+j*4)[0],'drum')for j in range(nd)];struct.pack_into('>I',data,0,add(struct.pack('>'+str(nd)+'I',*drums)))
 assert struct.unpack_from('>H',code,0x132a40+32*16+14)[0]==0
 data.extend(bytes(-len(data)%16));return data,mapping,n,nd

def arrange(mapping):
 src=mido.MidiFile(SOURCE);m=mido.MidiFile(ticks_per_beat=src.ticks_per_beat);last=max(sum(e.time for e in t)for t in src.tracks);meta=mido.MidiTrack();m.tracks.append(meta);ev={}
 for tr in src.tracks:
  t=0
  for e in tr:
   t+=e.time
   if e.type in('set_tempo','time_signature'):ev[t,e.type]=e
 prev=0
 for (t,_),e in sorted(ev.items()):meta.append(e.copy(time=t-prev));prev=t
 meta.append(mido.MetaMessage('end_of_track',time=last-prev))
 def notes(i):
  t=0;pending={};out=[]
  for e in src.tracks[i]:
   t+=e.time
   if e.type=='note_on'and e.velocity:pending.setdefault((e.channel,e.note),[]).append((t,e.velocity))
   elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
    q=pending.get((e.channel,e.note),[])
    if q:
     a,v=q.pop(0)
     if t>a:out.append((a,t,e.note,v))
  return out
 weak=lambda t:not(36<=t*0.285714/480<52 or 55<=t*0.285714/480<73)
 parts=[(0,8,110,64,1),(2,10,65,44,2),(4,3,74,78,2),(7,6,66,52,1),(9,7,68,85,1),(12,11,64,40,2),(16,0,116,64,1),(17,15,82,52,1),(19,10,65,78,2),(20,1,99,62,3),(27,8,65,42,2),(29,14,71,80,2),(32,13,65,46,2)]
 channels=iter([x for x in range(16)if x!=9]);report=[]
 def put(ns,ch,p,vol,pan,limit,label,drum=False):
  tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage('track_name',name=label));tr.extend([mido.Message('program_change',channel=ch,program=p),mido.Message('control_change',channel=ch,control=7,value=vol),mido.Message('control_change',channel=ch,control=10,value=pan),mido.Message('control_change',channel=ch,control=91,value=20 if not drum else 10)])
  ends=[];ev=[];kept=0
  for a,b,k,v in sorted(ns,key=lambda x:(x[0],x[2])):
   ends=[e for e in ends if e>a]
   if len(ends)>=limit:continue
   if weak(a):v=max(v,104 if not drum else 90)
   if drum:v=min(118,v)
   if not 21<=k<=108:continue
   ends.append(b);kept+=1;ev.extend([(a,1,k,v),(b,0,k,0)])
  t=0
  for at,on,k,v in sorted(ev):tr.append(mido.Message('note_on'if on else'note_off',channel=ch,note=k,velocity=v,time=at-t));t=at
  tr.append(mido.MetaMessage('end_of_track',time=max(0,last-t)));report.append(dict(part=label,notes=kept,program=p,volume=vol,capacity=limit))
 bass=[]
 for i,p,v,pan,limit in parts:
  ns=notes(i)
  if i==16:
   # Restore actual bass parts omitted by the first reduction; never invent a melodic note.
   pool=[(a,b,k,z)for j in(6,16,28,33)for a,b,k,z in notes(j)if (j==16 or weak(a))and k<=66]
   ns=[];end=-1
   for a,b,k,z in sorted(pool,key=lambda x:(x[0],x[2])):
    if a<end:continue
    ns.append((a,b,k,max(106,z)if weak(a)else z));end=b
  put(ns,next(channels),mapping[p],v,pan,limit,f'Original source {i}: MM3 program {p}')
 # Recover the low string accompaniment in sparse passages only.
 put([x for x in notes(31)if weak(x[0])],next(channels),mapping[14],58,60,2,'Recovered original low strings31')
 drum_map={35:31,36:31,37:41,38:41,42:44,43:27,45:29,46:37,47:30,49:59,51:58,52:59,54:44,57:59,81:44,84:44}
 drums=[(a,b,drum_map[k],v)for j in(23,24,25,26)for a,b,k,v in notes(j)if k in drum_map]
 # Continue the score's own kick/snare/hat groove across its sparse passages and two-second stop.
 bar=1920;template=[(a-61440,b-61440,k,v)for a,b,k,v in drums if 61440<=a<69120 and k in(31,41,44,37)]
 existing={(a,k)for a,b,k,v in drums};added=0
 for start in range(0,last,7680):
  if not weak(start):continue
  for a,b,k,v in template:
   at=start+a
   if at>=last or not weak(at):continue
   if any(key==k and abs(t-at)<100 for t,key in existing):continue
   # Fill quiet drum passages, not dense orchestrated sections.
   if sum(1 for t,key in existing if at-480<=t<at+480)>=5:continue
   drums.append((at,min(last,start+b),k,min(v,100)));existing.add((at,k));added+=1
 put(drums,9,127,99,64,3,'Original MM32 kick snare hats + source groove',True)
 m.save(OUT/'Spider-Dance-MM-Orchester-V3.mid');events=[]
 for tr in m.tracks:
  t=0
  for e in tr:
   t+=e.time
   if e.type in('note_on','note_off'):events.append((t,1 if e.type=='note_on'and e.velocity else -1))
 active=peak=0
 for t,d in sorted(events):active+=d;peak=max(peak,active)
 assert active==0
 info=dict(source=SOURCE.name,sourceSHA256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),seconds=m.length,parts=report,maxVoices=peak,continuedSourceDrumNotes=added,changes='Original first-arrangement MM3 melodic timbres. Recover original bass and low strings, rebalance weak section velocities. Actual original MM32 kick/snare/hats; continue source rhythm through sparse bars. No newly composed melody.')
 (OUT/'music.json').write_text(json.dumps(info,indent=2));return info

if __name__=='__main__':
 import argparse,shutil
 ap=argparse.ArgumentParser(description='Restore the first orchestral source with original MM samples and real MM drums.')
 ap.add_argument('source_midi',type=Path);ap.add_argument('baseline_rom',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--seq64',default=shutil.which('seq64_console'));ap.add_argument('--audition',action='store_true');args=ap.parse_args()
 assert args.seq64,'Pass --seq64 /path/to/seq64_console'
 SOURCE=args.source_midi;OUT=args.output;OUT.mkdir(parents=True,exist_ok=True)
 raw=args.baseline_rom.read_bytes();assert hashlib.sha256(raw).hexdigest()=='6e5d9e54ebdc717332395b4e709bda811d2463c5c89eda161d00e794ab26c464','Expected verified fitted-hat Layton baseline'
 b=Builder(raw);bank,mapping,n,nd=font(b);info=arrange(mapping);seq64=args.seq64;prefix=OUT/'Spider-Dance-MM-Orchester-V3'
 for a,z,opts in [('mid','mus',['--smartloop=true','--mastervol=88','--usecalls=false']),('mus','aseq',[])]:
  subprocess.run([seq64,'--in='+str(prefix.with_suffix('.'+a)),'--out='+str(prefix.with_suffix('.'+z)),'--abi=zelda','--dialect=communitymusic',*opts],check=True,stdout=(OUT/(a+'.log')).open('w'))
 sequence=prefix.with_suffix('.aseq').read_bytes();blob=bank+sequence;blob+=bytes(-len(blob)%16);place(b,1585,blob,compress=False);physical=b.r.entries[1585][2]
 struct.pack_into('>2I',b.code,0x132a40+32*16,physical-b.r.entries[3][2],len(bank));struct.pack_into('>H',b.code,0x132a40+32*16+12,n<<8|nd)
 struct.pack_into('>2I',b.code,0x132ef0+104*16,physical+len(bank)-b.r.entries[4][2],len(sequence));fp=0x132cd0+struct.unpack_from('>H',b.code,0x132cd0+104*2)[0];b.code[fp+1]=32
 place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(OUT/'test.z64').write_bytes(b.r.data)
 if not args.audition:
  print(info);print('bank',len(bank),'sequence',len(sequence),'instruments',n,'drums',nd);sys.exit(0)
 for j in range(2,128):
  if j!=104:struct.pack_into('>2I',b.code,0x132ef0+j*16,0x3f470,16)
 struct.pack_into('>2I',b.code,0x801a6bbc-0x800a5fe0,0x03e00008,0);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(OUT/'audition.z64').write_bytes(b.r.data)
 print(info);print('bank',len(bank),'sequence',len(sequence),'instruments',n,'drums',nd)
