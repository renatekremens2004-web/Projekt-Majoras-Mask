from pathlib import Path
import sys,struct,subprocess,json,hashlib
import mido
sys.path.insert(0,'/workspace/Projekt-Majoras-Mask/tools/layton');from reader import *
from build_native import Builder
def font4(b):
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
 for p,new in mapping.items():struct.pack_into('>I',data,8+new*4,obj(3,struct.unpack_from('>I',blobs[3],8+(2 if p==8 else p)*4)[0],'instrument'))
 dp=struct.unpack_from('>I',blobs[32])[0];drums=[obj(32,struct.unpack_from('>I',blobs[32],dp+j*4)[0],'drum')for j in range(nd)];struct.pack_into('>I',data,0,add(struct.pack('>'+str(nd)+'I',*drums)))
 assert struct.unpack_from('>H',code,0x132a40+32*16+14)[0]==0
 data.extend(bytes(-len(data)%16));return data,mapping,n,nd

out=Path('/tmp/spider-v4');src=mido.MidiFile(next(Path('/workspace/attachments').rglob('Undertale_-_Spider_Dance_(Full_Orchestra)_Use_2nd_Audio_Source.mid')));last=max(sum(e.time for e in t)for t in src.tracks)
b=Builder(Path('/tmp/layton/combined/test.z64').read_bytes());bank,mapping,n,nd=font4(b)
def notes(i):
 t=0;pending={};ns=[]
 for e in src.tracks[i]:
  t+=e.time
  if e.type=='note_on'and e.velocity:pending.setdefault((e.channel,e.note),[]).append((t,e.velocity))
  elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
   q=pending.get((e.channel,e.note),[])
   if q:
    a,v=q.pop(0)
    if t>a:ns.append((a,t,e.note,v))
 return ns
lead=notes(29);report=[]
def arrange(stem=False):
 m=mido.MidiFile(ticks_per_beat=480);meta=mido.MidiTrack();m.tracks.append(meta);meta.append(mido.MetaMessage('set_tempo',tempo=285714));meta.append(mido.MetaMessage('end_of_track',time=last));channels=iter([0,1,2,3,4,5,6]);parts=[(29,mapping[3] if False else 2,118,64,1),(0,mapping[12] if 12 in mapping else 26,60,55,1),(30,mapping[14],42,78,2),(31,mapping[1],69,50,2),(33,130,110,64,1),(19,mapping[14],35,78,2)]
 # MM3 instrument2 is not among V3 copies: add it below in place of unused copied bell instrument8.
 parts[0]=(29,mapping[8],118,64,2)
 for i,p,v,pan,cap in parts:
  if stem and i!=29:continue
  ch=next(channels);tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage('track_name',name=f'Original source{i}'));tr.extend([mido.Message('program_change',channel=ch,program=p if p<128 else 0),mido.Message('control_change',channel=ch,control=7,value=v),mido.Message('control_change',channel=ch,control=10,value=pan),mido.Message('control_change',channel=ch,control=91,value=8)])
  ev=[]
  for a,z,k,vel in notes(i):
   if i==0:k-=12;vel=72 if any(x<=a<y for x,y,_,_ in lead)else 100
   if i==29:vel=max(105,vel)
   if i==33:vel=max(100,vel)
   ev.extend([(a,1,k,vel),(z,0,k,0)])
  t=0
  for at,on,k,vel in sorted(ev):tr.append(mido.Message('note_on'if on else'note_off',channel=ch,note=k,velocity=vel,time=at-t));t=at
  tr.append(mido.MetaMessage('end_of_track',time=last-t));report.append(dict(source=i,program=p,notes=len(notes(i)),volume=v))
 if not stem:
  tr=mido.MidiTrack();m.tracks.append(tr);tr.extend([mido.Message('program_change',channel=9,program=127),mido.Message('control_change',channel=9,control=7,value=78)]);ev=[];dm={35:31,36:31,37:41,38:41,42:44,43:27,45:29,46:37,47:30,49:59,51:58,52:59}
  for a,z,k,v in notes(26):ev.extend([(a,1,dm[k],min(v,105)),(z,0,dm[k],0)])
  t=0
  for at,on,k,v in sorted(ev):tr.append(mido.Message('note_on'if on else'note_off',channel=9,note=k,velocity=v,time=at-t));t=at
  tr.append(mido.MetaMessage('end_of_track',time=last-t))
 return m
# Copy true pitched MM3 instrument2 graph by changing V3's unused copied bell slot to its original instrument pointer, then rebuild graph.
# font() source definition is reused with instrument2 in the original slot8 entry.
bank,mapping,n,nd=font4(b)
for stem in(False,True):
 name='melody'if stem else 'Spider-Dance-MM-V4';m=arrange(stem);m.save(out/(name+'.mid'));seq64='/tmp/layton/seq64/seq64_console'
 for a,z,opts in [('mid','mus',['--mastervol=88','--smartloop=true','--usecalls=false']),('mus','aseq',[])]:
  if a=='mus' and not stem:
   p=out/(name+'.mus');s=p.read_text();import re
   match=re.search(r'(start_chn4:\n)(.*?)(?=^\w+:)',s,re.S|re.M);assert match;s=s[:match.start(2)]+re.sub(r'instr \d+','instr 130',match[2])+s[match.end(2):];p.write_text(s)
  subprocess.run([seq64,'--in='+str(out/(name+'.'+a)),'--out='+str(out/(name+'.'+z)),'--abi=zelda','--dialect=communitymusic',*opts],check=True,stdout=subprocess.DEVNULL)
 bb=Builder(Path('/tmp/layton/combined/test.z64').read_bytes());seq=(out/(name+'.aseq')).read_bytes();place(bb,1585,bank+seq+bytes(-(len(bank)+len(seq))%16),compress=False);phy=bb.r.entries[1585][2];struct.pack_into('>2I',bb.code,0x132a40+32*16,phy-bb.r.entries[3][2],len(bank));struct.pack_into('>H',bb.code,0x132a40+32*16+12,n<<8|nd);struct.pack_into('>2I',bb.code,0x132ef0+104*16,phy+len(bank)-bb.r.entries[4][2],len(seq));fp=0x132cd0+struct.unpack_from('>H',bb.code,0x132cd0+104*2)[0];bb.code[fp+1]=32
 place(bb,49,bb.code,grow=False);romio.repair_checksum(bb.r.data)
 if not stem:(out/'test.z64').write_bytes(bb.r.data)
 for j in range(2,128):
  if j!=104:struct.pack_into('>2I',bb.code,0x132ef0+j*16,0x3f470,16)
 struct.pack_into('>2I',bb.code,0x801a6bbc-0x800a5fe0,0x03e00008,0);place(bb,49,bb.code,grow=False);romio.repair_checksum(bb.r.data);(out/(name+'-audition.z64')).write_bytes(bb.r.data)
(out/'arrangement.json').write_text(json.dumps(report,indent=2));print('Lead all',len(lead),'notes preserved; original source29 now foreground, only 6 melodic parts; source drum timing only.')
