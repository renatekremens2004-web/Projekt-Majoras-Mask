"""Three compact original OoT stomach pouches, streamed through native En_Holl doors."""
from pathlib import Path
import sys,struct,json,re,hashlib,math
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'jabu-stomach'),str(T/'layton')]
from reader import *
from install import *
from original_room import write_matrix
from serial_geometry import bake as bake_serial,collision_faces
from helpers import batches,tri_bits
from mouth import restore
from quest_dialogue import text_body
from build import object_text
P=Path(sys.argv[3]);baseData=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(baseData).hexdigest()=='1b6d862f1cff61ab1ca6b6ae1e74c1a1d69cc7b31cfb1f157402f1b8f24d5e8b','Use the documented V10 baseline';b=Builder(baseData);mouthRoom=(P/'mouth-room.bin').read_bytes();mouthScene=(P/'mouth-scene.bin').read_bytes();source=(P/'oot-scene.bin').read_bytes();props=json.loads((P/'props-original.json').read_text());props.update(json.loads((P/'props.json').read_text()))
allfaces=[];frames=[];bodies=[];propDL=[0]*7;rooms=[]
def corridor(room,idx):
 faces=[];tris=[]
 def quad(v,split=True):
  if split:
   width=max(math.dist(v[0],v[1]),math.dist(v[2],v[3]));height=max(math.dist(v[1],v[2]),math.dist(v[3],v[0]));nx=max(1,math.ceil(width/56));ny=max(1,math.ceil(height/56))
   if nx>1 or ny>1:
    def p(u,w):return tuple((1-u)*(1-w)*v[0][j]+u*(1-w)*v[1][j]+u*w*v[2][j]+(1-u)*w*v[3][j]for j in range(3))
    for x in range(nx):
     for y in range(ny):quad([p(x/nx,y/ny),p((x+1)/nx,y/ny),p((x+1)/nx,(y+1)/ny),p(x/nx,(y+1)/ny)],False)
    return
  v=[tuple(round(n) for n in p)for p in v];faces.append((0,v))
  a,b,c=v[:3];u=[b[j]-a[j]for j in range(3)];w=[c[j]-a[j]for j in range(3)];normal=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];axis=max(range(3),key=lambda j:abs(normal[j]));uv=(0,2)if axis==1 else(2,1)if axis==0 else(0,1)
  tris.extend([[(*v[j],0,v[j][uv[0]]*5,v[j][uv[1]]*5,170,114,127,255)for j in q]for q in((0,1,2),(0,2,3))])
 def tube(sections,rect_first=False):
  def ring(q,kind):
   z,y,w,h=q
   if z==430:base=[(-60,y,z),(-80,y+20,z),(-80,y+120,z),(-40,y+160,z),(40,y+160,z),(80,y+120,z),(80,y+20,z),(60,y,z)]
   elif kind:
    base=[(-w,y,z),(-w,y+h*.25,z),(-w,y+h*.75,z),(-w,y+h,z),(w,y+h,z),(w,y+h*.75,z),(w,y+h*.25,z),(w,y,z)]
   else:
    # Flat walking strip, smoothly arched roof; same winding at every seam.
    return [(-w,y,z)]+[(w*math.cos(math.pi*(1-j/14)),y+h*math.sin(math.pi*j/14),z)for j in range(1,14)]+[(w,y,z),(0,y,z)]
   out=[]
   for a,b in zip(base,base[1:]+base[:1]):out.extend([a,tuple((x+xx)/2 for x,xx in zip(a,b))])
   return out
  rings=[]
  for n,(s,t)in enumerate(zip(sections,sections[1:])):
   aa,bb=ring(s,rect_first and n==0),ring(t,False)
   # Smoothly blend the cross section, keeping exact supplied mouth boundary.
   steps=max(2,round(abs(s[0]-t[0])/24))
   for j in range(steps):
    f=j/steps;smooth=f*f*(3-2*f)
    rings.append([tuple(a[k]+(b[k]-a[k])*(f if k==2 else smooth)for k in range(3))for a,b in zip(aa,bb)])
  rings.append(ring(sections[-1],False))
  for aa,bb in zip(rings,rings[1:]):
   for j in range(16):quad([aa[j],bb[j],bb[(j+1)%16],aa[(j+1)%16]])
 def neck(k):
  z=-600*k;y=-320-40*k
  tube([(z-240,y,42,82),(z-330,y,28,64),(z-400,y+18,28,64),(z-470,y+18,40,82)],True)
 if idx<2:neck(idx)
 if idx>0:neck(idx-1)
 if idx==0:
  tube([(430,-200,60,160),(300,-230,46,100),(200,-262,30,64),(130,-262,40,82)])
  dl,mf=restore(room,mouthRoom,mouthScene);faces.extend(mf)
 else:dl=0
 # Close the gaps between the source's separate rest-pose skin panels.
 # This lining sits behind the original skin and retains both passage openings.
 floor,roof=-326-40*idx,-25-40*idx;front,back=130-600*idx,-325-600*idx;w=205
 shell=[
  [(-w,floor,back),(-w,floor,front),(-w,roof,front),(-w,roof,back)],
  [(w,floor,front),(w,floor,back),(w,roof,back),(w,roof,front)],
  [(-w,roof,back),(-w,roof,front),(w,roof,front),(w,roof,back)],
  [(-w,floor,front),(-w,floor,back),(w,floor,back),(w,floor,front)],
 ]
 for z,opening,top in[(front,46,-145-40*idx),(back,42,-238-40*idx)]:
  for x0,x1,y0,y1 in[(-w,-opening,floor,roof),(opening,w,floor,roof),(-opening,opening,top,roof)]:
   vs=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
   shell.append(vs if z==front else list(reversed(vs)))
 for vs in shell:quad(list(reversed(vs)))
 calls=[(0xda380003,segment_ptr(3,append(room,write_matrix([[int(i==j)for j in range(4)]for i in range(4)]),16)))]
 calls +=[struct.unpack_from('>2I',room,at)for at in range(0x6e0,0x790,8)];calls.extend([(0xd9fdffff,0),(0xd9fff9ff,0)])
 for vv,tt in batches(tris):
  addr=segment_ptr(3,append(room,b''.join(struct.pack('>3hH2h4B',*v)for v in vv),16));calls.append((0x01000000|(len(vv)<<12)|(len(vv)<<1),addr))
  for i in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[i]),tri_bits(*tt[i+1]))if i+1<len(tt)else(0x05000000|tri_bits(*tt[i]),0))
 if dl:calls.append((0xde000000,dl))
 calls.append((0xdf000000,0));return segment_ptr(3,append(room,b''.join(struct.pack('>2I',*v)for v in calls),8)),faces
for idx in range(3):
 room=bytearray((P/'oot-room9.bin').read_bytes());root,poses,stats=bake_serial(room,idx);frames.extend(poses);bodies.append(root);allfaces.extend(collision_faces(source,idx));print('original room',idx,stats['triangles'],'rear faces',stats['rearTriangles'])
 dl,faces=corridor(room,idx);allfaces.extend(faces)
 names=[('raab',0),('squid',1),('tv',4)]if idx==0 else [('skeleton',2),('woody',5)]if idx==1 else[('bones',3)]
 for name,j in names:propDL[j]=segment_ptr(3,model(room,props[name],{}))
 display=append(room,struct.pack('>2I',dl,0),8);shape=append(room,struct.pack('>BB2xII',0,1,segment_ptr(3,display),segment_ptr(3,display+8)))
 entries=[(idx,0,0,0,0)]
 if idx==0:entries +=[(31,0,0,0,0),(8,43,-320,-134,0),(9,-55,-320,-118,20),(12,-110,-320,-75,90)]
 if idx==1:entries +=[(10,43,-360,-734,0),(13,-80,-360,-740,20)]
 if idx==2:entries +=[(11,43,-400,-1334,0)]
 actors=append(room,b''.join(struct.pack('>H6hH',0x31,x,y,z,7,(yaw<<7)|127,127,role)for role,x,y,z,yaw in entries))
 cmds=[command(0x16,0,7),command(8),command(0x12,0,0x01010000),command(0x10,0,0xffff0100),command(0xa,0,segment_ptr(3,shape)),command(1,len(entries),segment_ptr(3,actors)),command(0x14)];room[:len(cmds)*8]=b''.join(cmds)
 rooms.append(bytes(room));(P/f'room{idx}.bin').write_bytes(room)
# Three independent room ranges share one uncompressed DMA allocation.
packed=bytearray();ranges=[]
for room in rooms:
 start=append(packed,room,16);ranges.append((start,start+len(room)))
basevr=place(b,1561,packed,compress=False)[0];rooms=[(basevr+a,basevr+c)for a,c in ranges]
# Solid TV cabinet; tiny dolls remain floor props.
x0,x1,z0,z1,y,Y=-120,-100,-91,-59,-320,-294
for q in[[(x0,y,z0),(x1,y,z0),(x1,Y,z0),(x0,Y,z0)],[(x1,y,z1),(x0,y,z1),(x0,Y,z1),(x1,Y,z1)],[(x0,y,z1),(x0,y,z0),(x0,Y,z0),(x0,Y,z1)],[(x1,y,z0),(x1,y,z1),(x1,Y,z1),(x1,Y,z0)],[(x0,Y,z1),(x1,Y,z1),(x1,Y,z0),(x0,Y,z0)]]:allfaces.append((0,q))
# Existing scene generator retains original palette and mouth exit. Replace only room list and add transitions.
scene=build_scene(mouthScene,rooms[0],allfaces,source);roomlist=append(scene,b''.join(struct.pack('>2I',*r)for r in rooms));trans=append(scene,b''.join(struct.pack('>bBbBH3hhH',i,0,i+1,0,0x18,0,-320-40*i,-370-600*i,(180<<7)|127,7)for i in range(2)))
cmds=[]
for j in range(0,80,8):
 c=scene[j:j+8]
 if c[0]==4:c=command(4,3,segment_ptr(2,roomlist))
 if c[0]==0x15:c=command(0x15,0,86)
 if c[0]==0x14:cmds.append(command(0xe,2,segment_ptr(2,trans)));cmds.append(c);break
 cmds.append(c)
scene[:len(cmds)*8]=b''.join(cmds);write_scene(b,1,place(b,1560,scene))
# Install two native C-up Tatl object hints.
bank,table=b.r.read(41),b.r.read(46);used={struct.unpack_from('>H',table,a)[0]for a in range(0,len(table),8)};ids=[n for n in range(0x19f0,0x19ff)if n not in used][:2];assert len(ids)==2
font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];widths=[int(float(s)*.75)for s in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
texts=['Hey, das ist doch ein 1A Fernseher, den kann man bestimmt noch benutzen, komm pack mit an.','Gruselig, der sieht ja schon fast lebendig aus.'];out=bytearray();index=bytearray();header=None
for at in range(0,len(table)-8,8):
 cur,style,start,end=struct.unpack_from('>HHI4xI',table,at);raw=bank[start&0xffffff:end&0xffffff]
 if 0x1900<=cur<0x19f0 and header is None:header=raw[:11]
 if cur==0xfffc:
  assert header
  for n,t in zip(ids,texts):
   index.extend(struct.pack('>HHI',n,0,0x07000000|len(out)));msg=header+text_body(t,widths).replace(b"\x19\xbf",b"\xbf");out.extend(msg.ljust((len(msg)+3)&~3,b'\0'))
 index.extend(struct.pack('>HHI',cur,style,0x07000000|len(out)));out.extend(raw)
index.extend(struct.pack('>HHI',0xffff,0,0x07000000|len(out)));ovr=b.r.entries[46][:2];nvr=place(b,46,index,compress=False)
for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 high=opcode>>26==15;val=lambda n:(((n+0x8000)>>16)if high else n)&0xffff;assert struct.unpack_from('>I',b.code,off)[0]==opcode|val(ovr[which]);struct.pack_into('>I',b.code,off,opcode|val(nvr[which]))
bankout=out
seq=(P/'music/Bull-Worm-MM.aseq').read_bytes();place(b,1587,seq+bytes(-len(seq)%16),grow=False,compress=False);musicRom=b.r.entries[1587][2]
ent=0x109b20+0x31*32;vstart,vend,base,end,_,prof,_,_=struct.unpack_from('>8I',b.code,ent);raw=bytes(b.r.read(1583));oldinfo=16+struct.unpack_from('>h',raw,18)[0];script=raw[oldinfo+80:oldinfo+90]
code,sym=object_text(P/'actor.o');ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,raw[prof-base:prof-base+32],16);info=append(data,struct.pack('>55I',*frames,*propDL)+script+bytes(2)+struct.pack('>2I2H',musicRom,len(seq),*(n&255 for n in ids))+struct.pack('>3I',*bodies),16)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,0x164,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));vr=place(b,1583,data);struct.pack_into('>8I',b.code,ent,*vr,base,base+len(data),0,base+profile,0,0)
from build_quest import write_core_and_bank
write_core_and_bank(b,bankout);romio.repair_checksum(b.r.data);Path(sys.argv[2]).write_bytes(b.r.data);print(json.dumps({'roomBytes':[(P/f'room{i}.bin').stat().st_size for i in range(3)],'hints':ids,'sequenceBytes':len(seq),'romSHA256':hashlib.sha256(b.r.data).hexdigest()},indent=2))
