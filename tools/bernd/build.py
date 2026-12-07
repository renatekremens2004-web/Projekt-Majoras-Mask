from pathlib import Path
from struct import *
import sys,math,json,re
from collections import defaultdict
from PIL import Image
sys.path[:0]=['/workspace/Fortschritt-DEBUG','/workspace/scratch/dritter-bruder','/workspace/scratch/morpheel']
import romio,build68 as u
from yaz import encode
from build68 import Code,headers,polygon_floor
from mips import *
from build83 import batches,tri_bits
from export_bps import BpsWriter
romio.DMA_OFFSET=0x1a8d0
ROOT=Path('/tmp/bernd');BASE=0x80d80000;ACTOR=0x29;SLOT=1567
MESSAGES={
 'city':(0x2a80,'Ich habe das Leben in dieser Stadt einfach satt! Ich habe genug!\nStändig dieses infernale Hämmern. Und jetzt soll auch noch der Karneval stattfinden.\nNein, ich werde mir diesen Mist nicht länger antun und ziehe um!'),
 'road':(0x2a81,'Dieser Mann da hat den ganzen Tag versucht sich durch diesen gigantischen Haufen Steine zu kloppen.\nUnd ist er auch nur ein kleines Stückchen weitergekommen? Nein, natürlich nicht.\nWer hätte ahnen können, dass eine Spitzhacke, so dünn wie ein Kleiderbügel keine Chance gegen einen riesigen Felsbrocken haben könnte.\nWas für ein Mist!'),
 'open':(0x2a82,'Na endlich hat jemand diesen Felsen beseitigt und damit diesen nervtötenden Lärm beseitigt.\nAber trotztdem weigere ich mich in diese Richtung zu gehen.\nDort riecht es nach Pferdeäpfel und Kuhscheiße. In anderen Worten, es riecht nach Mist!'),
 'swamp':(0x2a83,'Hier ist es wenigstens ruhig. Wenn man das Gesumme ignoriert. Und das Gequake. Und die Mücken.\nIch bin ein Brot. Kein schwimmendes Frühstück für Sumpfgetier.\nIch wollte meine Ruhe. Jetzt habe ich feuchte Füße. Mist.'),
 'mountain':(0x2a84,'Frische Bergluft. Herrliche Aussicht. So stand es bestimmt irgendwo.\nKeiner hat dazugeschrieben, dass mir hier die Kruste abfriert.\nIch ziehe weiter. Bevor mich jemand für einen tiefgekühlten Toast hält. Mist.'),
 'coast':(0x2a85,'Ein Zuhause am Meer. Das klingt wunderbar. Solange man nicht am Meer ist.\nSand in den Schuhen. Salz in der Kruste. Und irgendetwas kreischt die ganze Zeit.\nIch bin umgezogen, um dem Lärm zu entkommen. Nicht, um ihm beim Wellenmachen zuzuhören. Mist.'),
 'ikana':(0x2a86,'Endlich ein Ort, an dem alle still sind. Weil sie tot sind.\nUnd selbst die schaffen es nicht, mich in Ruhe zu lassen.\nSechs Orte. Drei Tage. Überall derselbe Mist. Ich hätte einfach zu Hause bleiben sollen.')}
# scene, scene DMA, room DMA, coordinates, angle, halfday/mode
LOC=[(0x6c,1531,1532,(1190,100,-790),180,128,0),(0x22,1277,1278,(-5200,69,1450),0,64,1),
 (0x45,1379,1380,(-70,61,-1220),180,32,2),(0,1158,1159,(-70,61,-1220),180,32,2),
 (0x50,1438,1439,(-620,8,800),180,16,3),(0x5a,1467,1468,(-620,8,800),180,16,3),
 (0x37,1351,1352,(1200,80,4400),0,8,4),(0x13,1186,1187,(-230,-371,4600),0,4,5)]
source=(ROOT/'base.z64').read_bytes();r=romio.Rom(source);code=bytearray(r.read(49))
# Safe allocator uses only verified zero gaps, keeping ROM at 64 MiB.
def place(slot,data,grow=True):
 data=bytes(data);rawlen=len(data);old=r.entries[slot]
 compressed=rawlen>50000 and slot not in (41,46,49)
 if compressed:
  original=data;data=encode(data);data=data.ljust((len(data)+15)&~15,b"\x00");assert romio.decode_yaz0(data)==original
 ranges=sorted((e[2],e[3]or e[2]+e[1]-e[0]) for i,e in enumerate(r.entries)if e[2]not in(0xffffffff,0)and i!=slot)
 merged=[]
 for a,b in ranges:
  if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
  else:merged.append((a,b))
 at=None
 if old[2]!=0xffffffff and old[3]==0:
  end=next((a for a,b in ranges if a>old[2]),len(r.data))
  if old[2]+len(data)<=end:at=old[2]
 if at is None:
  for (_,left),(right,_) in zip(merged,merged[1:]+[(len(r.data),len(r.data))]):
   left=(left+15)&~15
   if right-left>=len(data):
    match=re.search(b'\x00{'+str(len(data)+16).encode()+b',}',r.data[left:right])
    if match:at=(left+match.start()+15)&~15;break
 assert at is not None,('no gap',len(data))
 v=(r.virtual_end+4095)&~4095 if grow else old[0]
 if grow:r.virtual_end=v+rawlen
 r.entries[slot]=(v,v+rawlen,at,at+len(data) if compressed else 0);pack_into('>4I',r.data,romio.DMA_OFFSET+slot*16,*r.entries[slot]);r.data[at:at+len(data)]=data
 return v,v+rawlen
# Position-independent native actor.
p=Code(BASE);regs=(RA,S0,S1,S2,S3,S4)
p.label('init');p.constant(T0,0x3d800000)
for off in(0x58,0x5c,0x60):p.sw(T0,A0,off)
p.label('destroy');p.emit(0x03e00008);p.emit(0)
p.label('update');p.push(regs);p.move(S0,A0);p.move(S1,A1);p.constant(S2,0x801e6ef0)
p.lbu(T0,S2,0x3f42);p.compare(T0,2,"hide",equal=False)
p.lhu(S3,S0,0x1c);p.lw(T0,S2,0x18)
for mode in range(6):
 p.compare(S3,mode,'mode'+str(mode))
p.goto('hide')
for mode,key in enumerate(['city','road','swamp','mountain','coast','ikana']):
 p.label('mode'+str(mode));p.compare(T0,mode//2+1,'hide',equal=False);p.lhu(T1,S2,0xc)
 if mode%2==0:
  p.before(T1,u.clock(6),'hide');p.before(T1,u.clock(18),'hide',before=False)
 else:
  p.before(T1,u.clock(6),'hour_ok'+str(mode));p.before(T1,u.clock(18),'hide');p.label('hour_ok'+str(mode))
 p.ori(S4,ZERO,MESSAGES[key][0])
 if mode==1:
  # Read the native Milk Road boulder's switch flag, including destruction in this visit.
  p.move(A0,S1);p.ori(A1,ZERO,1);p.call(0x800b5b20)
  p.branch(4,V0,ZERO,'show');p.ori(S4,ZERO,MESSAGES['open'][0])
 p.goto('show')
p.label('show');p.relative_address(T1,'draw');p.sw(T1,S0,0x13c)
p.lw(T0,S0,4);p.ori(T0,T0,1);p.sw(T0,S0,4)
for off in(0,8):p.lw(T0,S0,0x24+off);p.sw(T0,S0,0x3c+off)
p.lw(T0,S0,0x28);p.mtc1(T0,0);p.constant(T0,0x42400000);p.mtc1(T0,2);p.cp1(0,0,0,2);p.imm(57,0,S0,0x40)
p.move(A0,S0);p.move(A1,S1);p.call(0x800b8254);p.branch(5,V0,ZERO,'accepted');p.sh(S4,S0,0x116)
p.move(A0,S1);p.call(0x80123894);p.branch(5,V0,ZERO,'done')
p.move(A0,S0);p.move(A1,S1);p.constant(A2,0x42c80000);p.move(7,ZERO);p.call(0x800b8364);p.goto('done')
p.label('accepted');p.move(A0,S1);p.move(A1,S4);p.move(A2,S0);p.call(0x80151df4);p.goto('done')
p.label('hide');p.sw(ZERO,S0,0x13c);p.sh(ZERO,S0,0x116);p.lw(T0,S0,4);p.addi(T1,ZERO,-2);p.op(0x24,T0,T0,T1);p.sw(T0,S0,4)
p.label('done');p.pop(regs)
p.label('draw');p.push(regs);p.move(S0,A0);p.move(S1,A1);p.lw(T0,S0,0x140);p.lw(S2,T0,0x10);p.lw(S3,S1,0)
p.lw(T0,S3,0x2b0);p.constant(T1,0xdb06003c);p.sw(T1,T0,0);p.constant(T1,0x1fffffff);p.op(0x24,T1,S2,T1);p.sw(T1,T0,4);p.addi(T0,T0,8);p.sw(T0,S3,0x2b0)
p.move(A0,S1);p.fixups.append((len(p.words),'model_dl',None,'constant')) if False else None
# A1 is a segmented address, filled when model offsets are known.
model_arg=len(p.words);p.constant(A1,0);p.call(0x800bdd44);p.pop(regs)
while p.pc%16:p.emit(0)
baseoff=p.pc-BASE;data=bytearray()
def add(raw):
 data.extend(bytes(-(baseoff+len(data))%16));o=baseoff+len(data);data.extend(raw);return o
profile=add(pack('>HBBIHHI4I',ACTOR,4,0,0x18,1,0,0x148,*(p.labels[k]for k in('init','destroy','update','draw'))))
verts=[];uv=[];normals=[];faces=defaultdict(list);mat=None
asset=ROOT/'assets/Bernd the bread'
for line in (asset/'Bernd the bread.obj').read_text().splitlines():
 parts=line.split()
 if not parts:continue
 if parts[0]=='v':verts.append(tuple(map(float,parts[1:4])))
 if parts[0]=='vn':normals.append(tuple(map(float,parts[1:4])))
 if parts[0]=='vt':uv.append(tuple(map(float,parts[1:3])))
 if parts[0]=='usemtl':mat=parts[1]
 if parts[0]=='f':
  vs=[tuple(int(t)-1 for t in s.split('/')[:3])for s in parts[1:]]
  for i in range(1,len(vs)-1):faces[mat].append((vs[0],vs[i],vs[i+1]))
groups=[]
for mat,fs in faces.items():
 img=Image.open(asset/('Bernd_Eye.png'if mat.endswith('26')else'Bernd.png')).convert('RGBA').resize((64,32),Image.Resampling.LANCZOS)
 t=add(b''.join(pack('>H',(red>>3)<<11|(g>>3)<<6|(b>>3)<<1|1)for red,g,b,a in img.getdata()))
 commands=[(0xe7000000,0),(0xe3001001,0),(0xd9f9c9ff,0),(0xd9ffffff,0x00020000),(0xfa000000,0xffffffff),(0xfb000000,0xffffffff),(0xfc127fff,0xfffff239),(0xd7000002,0xffffffff),(0xfd100000,0x0f000000|t),(0xe2001e01,0),(0xf5100000,0x07000000),(0xe6000000,0),(0xf3000000,0x077ff080),(0xe7000000,0),(0xf5102000,0x00014060),(0xf2000000,0x000fc07c)]
 for vs,ts in batches(fs):
  raw=bytearray()
  for vi,ui,ni in vs:
   x,y,z=verts[vi];s,tv=uv[ui]
   raw.extend(pack('>3hH2h4B',round(x*22.4),round((y-.3651)*22.4),round(z*22.4),0,round(s*2048),round((1-tv)*1024),*(round(n*127)&255 for n in normals[ni]),255))
  o=add(raw);commands.append((0x01000000|len(vs)<<12|len(vs)<<1,0x0f000000|o))
  for i in range(0,len(ts),2):commands.append((0x06000000|tri_bits(*ts[i]),tri_bits(*ts[i+1]))if i+1<len(ts)else(0x05000000|tri_bits(*ts[i]),0))
 commands.append((0xdf000000,0));groups.append(add(b''.join(pack('>II',a,b)for a,b in commands)))
dl=add(b''.join(pack('>II',0xde000000,0x0f000000|g)for g in groups)+pack('>II',0xdf000000,0))
p.words[model_arg]=0x3c050000|((0x0f000000|dl)>>16);p.words[model_arg+1]=0x34a50000|(dl&65535)
instr=p.build({});relocs=[0x82000000|i for i in(16,20,24,28)]
footer=pack('>9I',len(instr),len(data),0,0,4,*relocs);footer+=bytes(-(len(footer)+4)%16);footer+=pack('>I',len(footer)+4)
payload=instr+data+footer
vr=place(SLOT,payload);entry=0x109b20+ACTOR*32;assert code[entry:entry+32]==bytes(32)
pack_into('>8I',code,entry,*vr,BASE,BASE+len(payload),0,BASE+profile,0,0)
# Confirm actual rock switch parameter before compiling dialog condition.
rd=r.read(1278)
rock=[]
for _,op,n,ptr in headers(rd):
 if op==1:
  for i in range(n):
   pos=(ptr&0xffffff)+i*16
   if unpack_from('>H',rd,pos)[0]&0xfff==0x16d:rock.append(unpack_from('>H',rd,pos+14)[0]&127)
assert rock and set(rock)=={1},rock
for scene,ss,rs,pos,yaw,mask,mode in LOC:
 floor=polygon_floor(r.read(ss));pos=(pos[0],round(floor(*pos)),pos[2]);rd=bytearray(r.read(rs))
 extra=pack('>H6hH',ACTOR,*pos,mask>>7,(yaw<<7)-(65536 if yaw>=256 else 0),mask&127,mode)
 for off,op,n,ptr in list(headers(rd)):
  if op!=1:continue
  arr=rd[ptr&0xffffff:(ptr&0xffffff)+n*16];rd.extend(bytes(-len(rd)%16));o=len(rd);rd.extend(arr+extra);pack_into('>BB2xI',rd,off,1,n+1,0x03000000|o)
 old=pack('>2I',*r.entries[rs][:2]);new=pack('>2I',*place(rs,rd));sc=r.read(ss);place(ss,sc.replace(old,new),False)
 print('location',hex(scene),pos)
# Reuse native font widths and message paging; preserve every existing message.
u.MESSAGES=MESSAGES;u.write_gap=lambda rom,slot,data:place(slot,data,False)[1]
u.install_messages(r,code,Path('/workspace/scratch/morpheel/boss/z_message_nes85.c'),41,46,0xb2c9c)
cap=Path('/tmp/luigi-cap/actor-cap.bin').read_bytes();vr=place(167,cap);off=0x109b20+0xa4*32;pack_into('>2I',code,off,*vr);pack_into('>I',code,off+12,unpack_from('>I',code,off+8)[0]+len(cap))
place(49,code,False);romio.repair_checksum(r.data);target=bytes(r.data);(ROOT/'test.z64').write_bytes(target)
import numpy as np
changed=np.flatnonzero(np.frombuffer(source,dtype=np.uint8)!=np.frombuffer(target,dtype=np.uint8));w=BpsWriter(len(source),len(target))
for g in np.split(changed,np.flatnonzero(np.diff(changed)>16)+1):
 if len(g):a,b=int(g[0]),int(g[-1])+1;w.emit(0,a-w.position);w.literal(target[a:b])
w.emit(0,len(target)-w.position);patch=w.finish(source,target);assert romio.apply_bps(source,patch)==target
(ROOT/'Bernd-und-Luigi-Update.bps').write_bytes(patch);(ROOT/'dialoge.json').write_text(json.dumps(MESSAGES,ensure_ascii=False,indent=2));print('overlay bytes',len(payload),'patch',len(patch))
