from pathlib import Path
from struct import *
from collections import defaultdict
from PIL import Image
import sys,json,re,argparse
import romio,helpers as u
from helpers import headers,polygon_floor,batches,tri_bits
from yaz import encode
from export_bps import BpsWriter
p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('original',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
TOOL=Path(__file__).resolve().parent;ASSETS=TOOL.parent.parent/'assets/Joko-Klaas-Modellprobe'
ROOT=args.output.resolve();ROOT.mkdir(parents=True,exist_ok=True)
BASE=0x80e00000;ACTOR=0x2b;SLOT=1568
romio.DMA_OFFSET=0x1a8d0
source=args.baseline.read_bytes();r=romio.Rom(source);clean=romio.Rom(args.original.read_bytes());code=bytearray(r.read(49))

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
 if old[2] not in(0xffffffff,0):
  end=next((a for a,b in ranges if a>old[2]),len(r.data))
  usedend=old[3]or old[2]+old[1]-old[0]
  if old[2]+len(data)>usedend and any(r.data[usedend:old[2]+len(data)]):end=usedend
  if old[2]+len(data)<=end:at=old[2]
 if at is None:
  for (_,left),(right,_) in zip(merged,merged[1:]+[(len(r.data),len(r.data))]):
   left=(left+15)&~15
   if right-left>=len(data):
    window=bytearray(r.data[left:right])
    if old[2]not in(0xffffffff,0):
     a=max(left,old[2]);b=min(right,old[3]or old[2]+old[1]-old[0])
     if b>a:window[a-left:b-left]=bytes(b-a)
    match=next((m for m in re.finditer(b'\x00{16,}',window)if len(m[0])>=len(data)+16),None)
    if match:at=(left+match.start()+15)&~15;break
 assert at is not None,('no gap',slot,len(data))
 v=(r.virtual_end+4095)&~4095 if grow else old[0]
 if grow:r.virtual_end=v+rawlen
 if at!=old[2] and old[2]not in(0xffffffff,0):
  oldend=old[3]or old[2]+old[1]-old[0]
  assert all(b<=old[2]or a>=oldend for a,b in ranges)
  r.data[old[2]:oldend]=bytes(oldend-old[2])
 r.entries[slot]=(v,v+rawlen,at,at+len(data) if compressed else 0);pack_into('>4I',r.data,romio.DMA_OFFSET+slot*16,*r.entries[slot]);r.data[at:at+len(data)]=data
 return v,v+rawlen
LINES=[
(0,'Okay, Klaas. Wir haben hier exakt drei Tage Zeit, um den Untergang dieser Welt zu verhindern.\nIch möchte, daß du dich ein einziges Mal in deinem Leben konzentrierst!'),
(1,'Jo, keine Sorge, Joko. Ich bin die Konzentration in Person.'),
(0,'DREI TAGE hab ich gesagt!!\nWir müssen zuerst herausfinden, wie wir das Horror-Kid stoppen.'),
(1,'Vielleicht kann uns ja diese Maske hier helfen.'),
(0,'KLAAS, SETZ DIE BOMBENMASKE AB!\nDIE IST JA GEMEINGEFÄHRLICH!\nWO HAST DU DIE ÜBERHAUPT HER??'),
(1,"Hab ich so 'ner Oma abgekauft. Hat mich nur all unsere Rubine gekostet.\nHier, ich zeig dir, wie sie funktioniert!"),
(0,'KLAAAAASSS!!!!'),
(0,'Klaas, du absoluter Vollidiot, du hast uns gerade in die Luft gejagt!'),
(1,'Und noch viel schlimmer: Ich habe unsere Maske verloren.'),
(0,'Ey, Hauptsache, das Scheißding ist endlich aus deinen Händen.\nDu bringst uns mit deiner puren Blödheit noch um!!'),
(0,'Okay, Klaas, wir brauchen erst einmal einen Ort zum Schlafen.\nIch habe keine Lust, mir da draußen in der Kälte den Arsch abzufrieren.\nDu hast doch reserviert, oder?'),
(1,'Ähhhhhh...'),(0,'KLAAS!!!'),
(1,'Hey, Joko, dieser Ort gefällt mir gut. Alle in diesem Schuppen sehen so glücklich aus.'),
(0,'Klaas, der Typ da mit der Mütze sieht aus, als würde er gleich in Tränen ausbrechen.\nUnd den anderen dort mit dem grünen Oberteil würde ich nicht mit spitzen Gegenständen allein lassen.'),
(1,'Ja gut, aber der Wecker da sieht doch ganz lustig aus.')]
LINES+=[(0, 'Okay, Klaas, wo zum Teufel sind wir? Ich könnte schwören, wir sind jetzt schon dreimal am selben Baum vorbeigekommen.'), (1, 'Keine Sorge, Joko, immer der Nase nach!'), (0, 'Klaas, wann immer wir "deiner Nase nach" gehen, enden wir in irgendeiner wahnwitzigen Situation.'), (1, 'Das ist keine wahnwitzige Situation, es ist eine Bereicherung für unseren Alltag.'), (0, 'In irgendeinem verworrenen Gruselwald gestrandet zu sein ist keine Bereicherung!!'), (0, 'Alter, ich kann es einfach nicht fassen, daß wir wegen dir aus dem Deku-Palast geworfen wurden!'), (1, 'Okay, Joko, du mußt aber auch zugeben, daß der Deku-König überreagiert hat.'), (0, 'Überreagiert?! Klaas, du hast dem König ins Gesicht gesagt, daß das Blatt in seinem Schritt ziemlich klein ist!'), (1, 'Jaa guut, ich interessiere mich eben für Deku-Fashion.'), (0, 'Und dann hast du zu ihm gesagt, daß er völlig am Übertreiben ist und mal runterkommen soll.'), (1, 'Na ja, der hat mir einfach einen sehr schlechten Vibe gegeben.'), (0, 'Klaas, seine Tochter wurde entführt! Natürlich ist der König aufgebracht!!'), (0, 'Warum bin ich dir nur wieder an diesen verrückten Ort gefolgt? Ehrlich, warum tu ich mir das eigentlich an?\nDer Mond kommt immer näher und wir haben einen ganzen Tag verschwendet, weil du zu blöd warst, das Hotel zu reservieren.\nUnd jetzt versuchst du, unsere Zeitverschwendung zu kompensieren, indem du uns an diesen Ort bringst.'), (1, 'Aber nein, Joko, das ist doch keine Zeitverschwendung. Diese Piraten haben Lulus Eier und wir holen sie uns heute zurück.\nWir werden wahre Helden sein, vertrau mir!'), (0, 'Und wie sollen wir bitte an diesen Piraten vorbeikommen? Na, du Schlaumeier? Irgendwelche Ideen?'), (1, 'Also, wenn du mich unter Druck setzt, dann wird das natürlich nichts, ne?'), (0, 'Das war ja mal wieder ein Riesenreinfall. Wir haben nicht ein einziges Ei mitgenommen und meine Schuhe sind voller Meerwasser.'), (1, 'Haha, denkste, Joko. Aber schau mal, was ich hier habe. Eins der Eier habe ich mitgehen lassen.'), (0, 'Klaas... Das ist ein verdammter Golfball!!')]
# Day three: the failed and intact journeys remain mutually exclusive.
LINES += [
(1,'Oh Mann, Joko. Du siehst ja aus wie ein Eiszapfen, du lieber Scholli.'),
(0,'Das weiß ich selber! Hier draußen ist es bitterkalt. Warum liegt hier immer noch Schnee um diese Zeit?'),
(1,'Tja, vielleicht ist der Klimawandel wohl doch nicht so eine schlimme Sache, was?'),
(0,'Diese Aussage werde ich nicht mit einer Antwort würdigen.'),
(1,'Aber das war doch gerade eine Antwort.'),(0,'Klaas?'),(1,'Ja?'),(0,'Halt die Fresse!'),
(0,'Klaas, mir gefällt das hier ganz und gar nicht. Die Typen sehen aus, als wären sie seit 3000 Jahren tot.'),
(1,'Na ja, du hast dich seit unserer Zeit auf VIVA auch nicht gerade gut gehalten.'),
(0,'DAS MEIN ICH DOCH GAR NICHT! Das da sind wortwörtlich Skelette! Skelette, Klaas!'),
(1,'Wieso? Die Kollegen sehen doch ganz nett aus.'),
(0,'Wenn du auch nur ein falsches Wort mit denen wechselst, dann erwürg ich dich auf der Stelle.'),
(1,'In diesem Tal ist sowieso alles tot, da kann man sich doch ruhig anpassen.'),
(0,'Klaas, wir haben nicht mal mehr 24 Stunden und haben nichts auf die Kette gekriegt, außer uns mit den Piraten anzulegen.\nWenn du irgendwelche Ideen hast, wie wir dieses Monstrum am Firmament aufhalten, dann behalt sie bitte nicht für dich.'),
(1,'Hm... Also ich persönlich kenne mich nicht mit wütenden Himmelskörpern aus.\nAber vielleicht ja der Alte vom Observatorium. Dieser Methusalem hat bestimmt schlaue Ideen.'),
(0,'Klaas! Das ist die Idee. Der weise Mann vom Observatorium kann uns bestimmt mehr erzählen.'),
(0,'Oh weiser Mann, wir ersuchen dich um deine Unterstützung.'),
(2,'Hmm, ja, ich beobachte den Mond nun schon länger, und so nahe ist er unserem Planeten bisher noch nicht gekommen. Es ist höchst beunruhigend.'),
(1,'Ja, aber wie zum Fick halten wir das olle Ding jetzt auf?'),
(2,'Derjenige, der die vier Beschützer unseres Landes ruft, wird genug Kraft bündeln können, um den Mond zu stoppen.'),
(1,'Ja super, vier Typen, und wo sind die jetzt?'),
(2,'Ihr findet sie im Sumpf. In den Bergen. Im Meer. Und im Canyon.'),
(0,'Was?? Hätten Sie uns das nicht früher sagen können?'),
(1,"Hey hey, nimm's geschmeidig, Joko. Wir hätten ihn ja auch ruhig früher fragen können."),
(0,'Früher fragen? Klaas, deinetwegen haben wir drei Tage lang unsere Zeit verschwendet!\nWir werden Termina niemals retten können. Das ist ja schrecklich!!'),
(1,'Warte, Joko, eine letzte Idee hab ich noch!'),
(0,'Ey, ich kann es nicht fassen, wir sind so am Arsch, Mann. Das ist das Schlimmste, was uns je passiert ist.'),
(1,'Ach Joko, mein Freund. Ich bin mir sicher, wenn wir das hier überleben, wird uns bestimmt noch was Schlimmeres widerfahren. Mach dir da keine Sorgen.'),
(0,'WIE SOLLEN WIR DAS BITTE ÜBERLEBEN?! DER SCHEISSMOND ZERMALMT HIER BALD ALLES!!'),
(1,"Komm, mein Bester, ich spendier dir 'nen Chateau Romani, und dann kommst du schon wieder auf andere Gedanken. Was sagst du?"),
(0,'Ich hasse dieses Abenteuer!')]
idx=r.read(46);occupied={unpack_from('>H',idx,i)[0]for i in range(0,len(idx)-7,8)};ids=[i for i in range(0x2f00,0x3000)if i not in occupied][:len(LINES)]
MESSAGES={str(i):(tid,(['Joko: ','Klaas: ','Astronom: '][who])+text)for i,((who,text),tid)in enumerate(zip(LINES,ids))}
def message_space(rom,slot,data):
 if slot==41:
  # Swap two cached files: a full scene can use Yaz0; streamed message bytes cannot.
  scene_slot=1563;scene=bytes(r.read(scene_slot));packed=encode(scene);packed=packed.ljust((len(packed)+15)&~15,b'\0')
  oldbank=r.entries[41];oldscene=r.entries[scene_slot]
  assert oldbank[3]==oldscene[3]==0 and len(packed)<=oldbank[1]-oldbank[0]
  assert len(data)<=oldscene[1]-oldscene[0]
  for entry in[oldbank,oldscene]:
   a,b=entry[2],entry[2]+entry[1]-entry[0]
   assert all(i in[41,scene_slot]or e[2]in(0,0xffffffff)or(e[3]or e[2]+e[1]-e[0])<=a or e[2]>=b for i,e in enumerate(r.entries))
   r.data[a:b]=bytes(b-a)
  r.data[oldbank[2]:oldbank[2]+len(packed)]=packed
  r.entries[scene_slot]=(*oldscene[:2],oldbank[2],oldbank[2]+len(packed))
  r.entries[41]=(*oldbank[:2],0xffffffff,0)
  for i in[41,scene_slot]:pack_into('>4I',r.data,romio.DMA_OFFSET+16*i,*r.entries[i])
  assert bytes(r.read(scene_slot))==scene
  print('Lossless scene compression frees message space:',len(scene),'->',len(packed))
 return place(slot,data,slot==46)[1]
u.MESSAGES=MESSAGES;u.write_gap=message_space;u.install_messages(r,code,TOOL/'font_widths.h',41,46,0xb2c9c)
next_text_table=min((e[0]for e in r.entries if e[0]>r.entries[46][0]),default=0xffffffff)
assert r.entries[46][1]<=next_text_table,'German message index needs relocation before adding more IDs'
# Read the position-independent C object. Local jumps are converted to relative branches.
elf=(TOOL/'actor.o').read_bytes();shoff=unpack_from('>I',elf,32)[0];sh=[unpack_from('>10I',elf,shoff+i*40)for i in range(unpack_from('>H',elf,48)[0])];st=sh[unpack_from('>H',elf,50)[0]];names=elf[st[4]:st[4]+st[5]]
def secname(h):return names[h[0]:].split(b'\0')[0]
def sec(n):
 h=next(h for h in sh if secname(h)==n);return bytearray(elf[h[4]:h[4]+h[5]])
text=sec(b'.text');symh=next(h for h in sh if secname(h)==b'.symtab');strings=sh[symh[6]];strings=elf[strings[4]:strings[4]+strings[5]];symbols={}
for off in range(symh[4],symh[4]+symh[5],16):
 n,val,size,info,other,section=unpack_from('>IIIBBH',elf,off);symbols[strings[n:].split(b'\0')[0].decode()]=val
for off,rel in iter_unpack('>II',sec(b'.rel.text')):
 w=unpack_from('>I',text,off)[0];assert rel&255==4 and w>>26==2,(hex(off),rel&255,hex(w));pack_into('>I',text,off,0x10000000|((w-(off//4+1))&65535))
wrapper_size=160;text_end=(wrapper_size+len(text)+15)&~15
payload=bytearray(text_end);payload[wrapper_size:wrapper_size+len(text)]=text
def add(raw):
 payload.extend(bytes(-len(payload)%16));o=len(payload);payload.extend(raw);return o
profile=add(bytes(32));info_at=add(bytes(220))
scripts=[]
for loc,(start,end)in enumerate([(0,7),(7,10),(10,13),(13,16),(16,21),(21,28),(28,32),(32,35),(35,43),(43,49),(49,52),(52,62),(62,67)]):
 for own in range(2):
  script=bytearray()
  for line in range(start,end):
   who=LINES[line][0]
   if who==2:script.extend(b'\x09\x00\x00')
   script.append(0x18 if who==own else 0x17);script.extend(pack('>BH',0xe,ids[line]));script.append(0xc)
  if loc==0:script.extend(b'\x09\x00\x00')
  script.extend(b'\x12\x10');scripts.append(add(script)-info_at)
# Model buffer, segmented at B. Body geometry is shared by the two heads.
mesh=bytearray()
def ma(raw):
 mesh.extend(bytes(-len(mesh)%16));off=len(mesh);mesh.extend(raw);return off
root=ASSETS/'Quellen/Bond';vs=[];uv=[];normals=[];faces=[];mat=None
for l in next(root.glob('*.obj')).read_text().splitlines():
 p=l.split()
 if not p:continue
 if p[0]=='v':vs.append(tuple(map(float,p[1:4])))
 if p[0]=='vt':uv.append(tuple(map(float,p[1:3])))
 if p[0]=='vn':normals.append(tuple(map(float,p[1:4])))
 if p[0]=='usemtl':mat=int(p[1].split('-')[-1])
 if p[0]=='f':
  inds=[tuple(int(t)-1 for t in s.split('/')) for s in p[1:]]
  for j in range(1,len(inds)-1):faces.append((mat,[inds[0],inds[j],inds[j+1]]))
tex={};mat=None
for l in next(root.glob('*.mtl')).read_text().splitlines():
 if l.startswith('newmtl '):mat=int(l.split()[-1].split('-')[-1])
 if l.startswith('map_Kd '):tex[mat]=root/l.split()[-1]
# Clips each triangle into <=32x32 texture tiles, respecting N64 TMEM capacity.
def clip(poly,axis,bound,greater):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  aa=a[axis]>=bound-1e-8 if greater else a[axis]<=bound+1e-8;bb=b[axis]>=bound-1e-8 if greater else b[axis]<=bound+1e-8
  if aa:out.append(a)
  if aa!=bb:
   t=(bound-a[axis])/(b[axis]-a[axis]);out.append(tuple(x+(y-x)*t for x,y in zip(a,b)))
 return out
factor=65/1.848764;variants=ASSETS;groups=defaultdict(list)
joint_ids=json.loads((TOOL/'vertex-joints.json').read_text())
for mat,face in faces:
 for variant in (['body']if mat<15 else['Joko','Klaas']):
  av=[sum(vs[e[0]][j]for e in face)/3 for j in range(3)];back=mat>=15 and av[2]<-.145
  path=tex[mat]if mat<15 else variants/(variant+('-hair.png'if av[1]>1.747 else'-skin.png')if back else variant+'-face.png')
  points=[]
  for vi,ui,ni in face:
   x,y,z=vs[vi];s,t=uv[ui]
   if mat>=15:s=(x+.125)/.16;t=(y-1.61)/.235
   nx,ny,nz=normals[ni]
   points.append((max(0,min(1,s)),max(0,min(1,1-t)),(x+.04)*factor*16,(y+.004316)*factor*16,(z+.12)*factor*16,nx,ny,nz,*[int(j==joint_ids[vi]) for j in range(21)]))
  groups[(variant,str(path))].append(points)
joint_ids=json.loads((TOOL/'vertex-joints.json').read_text())
# Supplied Katamari golf ball, scaled to a small ball resting in the right palm.
vv=[];tt=[];ff=[]
for line in (ASSETS/'Golfball/model.obj').read_text().splitlines():
 p=line.split()
 if not p:continue
 if p[0]=='v':vv.append(tuple(map(float,p[1:4])))
 if p[0]=='vt':tt.append(tuple(map(float,p[1:3])))
 if p[0]=='f':
  face=[tuple(int(k)-1 for k in x.split('/')[:2])for x in p[1:]]
  for j in range(1,len(face)-1):ff.append([face[0],face[j],face[j+1]])
center=[(max(v[j]for v in vv)+min(v[j]for v in vv))/2 for j in range(3)];radius=max(sum((v[j]-center[j])**2 for j in range(3))**.5 for v in vv)
path=str(ASSETS/'Golfball/texture32.png');Image.open(next((ASSETS/'Golfball/textures').glob('*.png'))).resize((32,32),Image.Resampling.LANCZOS).save(path)
for face in ff:
 points=[]
 for vi,ui in face:
  v=[(vv[vi][j]-center[j])/radius for j in range(3)];sx,sy=tt[ui]
  # Bind-space right wrist from GoldenEye; follow joint matrix 15 during the reveal.
  x=(.254+.04)*factor*16+v[0]*20;y=(1.043+.004316)*factor*16+36+v[1]*20;z=(.007+.12)*factor*16+v[2]*20
  points.append((sx,1-sy,x,y,z,*v,*[int(j==15)for j in range(21)]))
 groups[('golf',path)].append(points)
texture_count=0;triangle_count=0
part_dls=defaultdict(list)
for (variant,path),polys in groups.items():
 image=Image.open(path).convert('RGBA');w,h=image.size
 for ty in range(0,h,32):
  for tx in range(0,w,32):
   clipped=[]
   for poly in polys:
    poly=clip(poly,0,tx/w,True);poly=clip(poly,0,min(w,tx+32)/w,False)if poly else[];poly=clip(poly,1,ty/h,True)if poly else[];poly=clip(poly,1,min(h,ty+32)/h,False)if poly else[]
    if len(poly)>=3:
     for j in range(1,len(poly)-1):clipped.append((poly[0],poly[j],poly[j+1]))
   if not clipped:continue
   tile=Image.new('RGBA',(32,32))
   for y in range(32):
    for x in range(32):tile.putpixel((x,y),image.getpixel((min(w-1,tx+x),min(h-1,ty+y))))
   t=ma(b''.join(pack('>H',(red>>3)<<11|(g>>3)<<6|(b>>3)<<1|1)for red,g,b,a in tile.getdata()));texture_count+=1
   cmds=[(0xe7000000,0),(0xe3001001,0),(0xd9f9c9ff,0),(0xd9ffffff,0x20000),(0xfa000000,0xffffffff),(0xfb000000,0xffffffff),(0xfc127fff,0xfffff239),(0xd7000002,0xffffffff),(0xfd100000,0x0b000000|t),(0xe2001e01,0),(0xf5100000,0x07094250),(0xe6000000,0),(0xf3000000,0x073ff100),(0xe7000000,0),(0xf5101000,0x00094250),(0xf2000000,0x0007c07c)]
   for vertices,triangles in batches(clipped):
    ordered=sorted(range(len(vertices)),key=lambda k:max(range(21),key=lambda j:vertices[k][8+j]))
    remap={old:new for new,old in enumerate(ordered)}
    triangles=[tuple(remap[k]for k in tri)for tri in triangles]
    vertices=[vertices[k]for k in ordered]
    raw=bytearray();joints=[]
    for vertex in vertices:
     s,tt,x,y,z,nx,ny,nz=vertex[:8];joints.append(max(range(21),key=lambda j:vertex[8+j]))
     length=max(1e-6,(nx*nx+ny*ny+nz*nz)**.5);raw.extend(pack('>3hH2h4B',round(x),round(y),round(z),0,round((s*w-tx)*32),round((tt*h-ty)*32),*(round(n/length*127)&255 for n in(nx,ny,nz)),255))
    vo=ma(raw);first=0
    while first<len(vertices):
     last=first+1
     while last<len(vertices)and joints[last]==joints[first]:last+=1
     cmds.extend([(0xda380000,0x0c000000+joints[first]*64),(0x01000000|(last-first)<<12|last<<1,0x0b000000|vo+first*16),(0xd8380002,64)])
     first=last
    for j in range(0,len(triangles),2):cmds.append((0x06000000|tri_bits(*triangles[j]),tri_bits(*triangles[j+1]))if j+1<len(triangles)else(0x05000000|tri_bits(*triangles[j]),0))
    triangle_count+=len(triangles)
   cmds.append((0xdf000000,0));part_dls[variant].append(ma(b''.join(pack('>2I',*c)for c in cmds)))
models=[]
for variant in ['Joko','Klaas']:
 models.append(ma(b''.join(pack('>2I',0xde000000,0x0b000000|off)for off in part_dls['body']+part_dls[variant])+pack('>2I',0xdf000000,0)))
golf_model=ma(b''.join(pack('>2I',0xde000000,0x0b000000|off)for off in part_dls['golf'])+pack('>2I',0xdf000000,0))
mask=bytearray(clean.read(693))
for off in range(0,0x440,16):
 x,y,z=unpack_from('>3h',mask,off);pack_into('>3h',mask,off,round(-z*.14),round((y+279)*.14+1.739*factor*16),round((x-382)*.14+48));nx,ny,nz=unpack_from('>3b',mask,off+12);pack_into('>3b',mask,off+12,-nz,ny,nx)
for off in [0x4e0,0x5e8]:pack_into('>2I',mask,off,0xe7000000,0) # Static NPC mask: no player-owned texture scroll lists.
rig_at=ma((TOOL/'rig-matrices.bin').read_bytes());mask_at=ma(mask);assert len(mask)==4608
mask_wrapper=ma(b''.join(pack('>2I',*c)for c in[(0xda380000,0x0c000000),(0xde000000,0x0a0005c0),(0xd8380002,64),(0xdf000000,0)]));assert mask_wrapper==mask_at+4608
empty=ma(pack('>2I',0xdf000000,0));mesh_at=add(mesh)
# Wrappers pass the relocated metadata to C without absolute local pointers.
for idx,name in enumerate(['init','destroy','update','draw']):
 off=idx*40;delta=info_at-(off+16);target=wrapper_size+symbols[name]
 words=[0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(delta&65535),0x04110000|((target-(off+24))//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020]
 for k,word in enumerate(words):pack_into('>I',payload,off+k*4,word)
pack_into('>HBBIHHI4I',payload,profile,ACTOR,4,0,0x18,1,0,0x168,*(BASE+i*40 for i in range(4)))
pack_into('>5Ii8I4H2HI',payload,info_at,*models,mask_at,empty,mesh_at-info_at,wrapper_size+symbols['launch_cb']-info_at,*scripts[:8],*(ids[j]for j in[0,7,10,13]),15,15,(120-info_at)&0xffffffff)
pack_into('>I',payload,info_at+72,rig_at)
route_at=add((TOOL/'routes.bin').read_bytes())
pack_into('>6I',payload,info_at+76,*[route_at-info_at+p['offset'] for p in json.loads((TOOL/'routes.json').read_text())])
pack_into('>8I4HI',payload,info_at+104,*scripts[8:16],*(ids[j]for j in[16,21,28,32]),golf_model)
pack_into('>10I5H',payload,info_at+148,*scripts[16:],*(ids[j]for j in[35,43,49,52,62]))
day3routes=json.loads((TOOL/'routes-day3.json').read_text());day3_at=add((TOOL/'routes-day3.bin').read_bytes())
pack_into('>2Ii',payload,info_at+200,*[day3_at-info_at+p['offset']for p in day3routes[:2]],wrapper_size+symbols['astro_cb']-info_at)
pack_into('>2I',payload,info_at+212,*[day3_at-info_at+p['offset']for p in day3routes[2:]])
payload.extend(bytes(-len(payload)%16));rel=[0x82000000|(profile-text_end+j)for j in[16,20,24,28]];footer=pack('>9I',text_end,len(payload)-text_end,0,0,4,*rel);footer+=bytes(-(len(footer)+4)%16);footer+=pack('>I',len(footer)+4);payload.extend(footer)
vr=place(SLOT,payload);entry=0x109b20+ACTOR*32;assert code[entry:entry+32]==bytes(32);pack_into('>8I',code,entry,*vr,BASE,BASE+len(payload),0,BASE+profile,0,0)
# Two actors per region; native half-day flags also handle re-entry and dawn transitions.
locations=[(1537,1538,[(-440,0,350,25),(-370,0,350,335)],128,0),(1331,1332,[(-500,-77,1950,0),(-420,-77,2020,0)],192,1),(1487,1488,[(130,0,230,25),(200,0,230,335)],128,2),(1194,1195,[(-70,-8,70,25),(-15,-8,70,335)],64,3),(1531,1532,[(206,100,-780,90),(206,100,-780,90)],128,4),(1498,1503,[(-920,0,200,25),(-850,0,200,335)],32,5),(1325,1326,[(-70,0,3070,25),(0,0,3070,335)],16,6),(1192,1193,[(100,55,1250,25),(170,55,1250,335)],32,7),(1331,1332,[(-6460,-322,-700,25),(-6390,-314,-700,335)],16,8)]
locations += [(1438,1439,[(-160,0,700,25),(-160,0,780,335)],8,9),
 (1467,1468,[(-160,0,700,25),(-160,0,780,335)],8,9),
 (1374,1375,[(110,30,360,25),(180,30,360,335)],4,10),
 (1531,1532,[(1000,100,-650,25),(1070,100,-650,335)],8,11),
 (1319,1321,[(-25,-84,-180,65),(-20,-84,-100,95)],8,12),
 (1319,1320,[(60,-480,800,180),(60,-480,800,180)],8,14),
 (1194,1195,[(-70,-8,70,25),(-15,-8,70,335)],4,13)]
room_extras={}
for ss,rs,points,maskbits,loc in locations:
 floor=polygon_floor(r.read(ss));extra=bytearray()
 for role,(x,y,z,yaw)in enumerate(points):
  y=round(floor(x,y,z));extra.extend(pack('>H6hH',ACTOR,x,y,z,maskbits>>7,(yaw<<7)-(65536 if yaw>=256 else 0),maskbits&127,loc*2+role));print('placement',loc,role,x,y,z)
 room_extras.setdefault((ss,rs),bytearray()).extend(extra)
for (ss,rs),extra in room_extras.items():
 rd=bytearray(r.read(rs))
 for off,op,n,ptr in list(headers(rd)):
  if op!=1:continue
  arr=rd[ptr&0xffffff:(ptr&0xffffff)+n*16];rd.extend(bytes(-len(rd)%16));offset=len(rd);rd.extend(arr+extra);pack_into('>BB2xI',rd,off,1,n+len(extra)//16,0x03000000|offset)
 old=pack('>2I',*r.entries[rs][:2]);new=pack('>2I',*place(rs,rd));sc=r.read(ss);place(ss,sc.replace(old,new),False)
place(49,code,False);romio.repair_checksum(r.data);target=bytes(r.data);(ROOT/'test.z64').write_bytes(target)
import numpy as np
changed=np.flatnonzero(np.frombuffer(source,dtype=np.uint8)!=np.frombuffer(target,dtype=np.uint8));w=BpsWriter(len(source),len(target))
for g in np.split(changed,np.flatnonzero(np.diff(changed)>16)+1):
 if len(g):a,b=int(g[0]),int(g[-1])+1;w.emit(0,a-w.position);w.literal(target[a:b])
w.emit(0,len(target)-w.position);patch=w.finish(source,target);assert romio.apply_bps(source,patch)==target;(ROOT/'Build-Delta-gegen-Bernd.bps').write_bytes(patch)
(ROOT/'metadata.json').write_text(json.dumps({'base':BASE,'profile':profile,'info':info_at,'symbols':symbols,'textOffset':wrapper_size,'locations':locations,'ids':ids,'mesh':mesh_at,'triangles':triangle_count},indent=2));(ROOT/'dialoge.txt').write_text('\n\n'.join(text for _,text in MESSAGES.values()))
print('Overlay',len(payload),'mesh',len(mesh),'texture tiles',texture_count,'triangles',triangle_count,'patch',len(patch))
