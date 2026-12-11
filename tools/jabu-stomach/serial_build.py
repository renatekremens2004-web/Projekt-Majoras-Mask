"""Three compact original OoT stomach pouches, streamed through native En_Holl doors."""
from pathlib import Path
import sys,struct,json,re,hashlib,math
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'jabu-stomach'),str(T/'layton')]
from reader import *
from install import *
from original_room import write_matrix
from serial_geometry import bake as bake_serial,collision_faces
from helpers import batches,tri_bits
from organic_profiles import oval, RING_SIZE
from mouth import restore
from quest_dialogue import text_body
from build import object_text
P=Path(sys.argv[3]);baseData=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(baseData).hexdigest()=='1b6d862f1cff61ab1ca6b6ae1e74c1a1d69cc7b31cfb1f157402f1b8f24d5e8b','Use the documented V10 baseline';b=Builder(baseData);mouthRoom=(P/'mouth-room.bin').read_bytes();mouthScene=(P/'mouth-scene.bin').read_bytes();source=(P/'oot-scene.bin').read_bytes();props=json.loads((P/'props-original.json').read_text());props.update(json.loads((P/'props.json').read_text()))
allfaces=[];frames=[];bodies=[];caps=[];propDL=[0]*7;rooms=[]
def corridor(room,idx):
 faces=[];tris=[]
 def quad(v,split=True):
  if split:
   width=max(math.dist(v[0][:3],v[1][:3]),math.dist(v[2][:3],v[3][:3]));height=max(math.dist(v[1][:3],v[2][:3]),math.dist(v[3][:3],v[0][:3]));nx=max(1,math.ceil(width/56));ny=max(1,math.ceil(height/56))
   if nx>1 or ny>1:
    def p(u,w):return tuple((1-u)*(1-w)*v[0][j]+u*(1-w)*v[1][j]+u*w*v[2][j]+(1-u)*w*v[3][j]for j in range(len(v[0])))
    for x in range(nx):
     for y in range(ny):quad([p(x/nx,y/ny),p((x+1)/nx,y/ny),p((x+1)/nx,(y+1)/ny),p(x/nx,(y+1)/ny)],False)
    return
  v=[tuple(round(n) for n in p)for p in v]
  a,b,c=v[:3];u=[b[j]-a[j]for j in range(3)];w=[c[j]-a[j]for j in range(3)];normal=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];axis=max(range(3),key=lambda j:abs(normal[j]));uv=(0,2)if axis==1 else(2,1)if axis==0 else(0,1)
  for q in((0,1,2),(0,2,3)):
   a,b,c=[v[j][:3]for j in q]
   cross=[(b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])]
   if not any(cross):continue
   faces.append((0,[a,b,c]))
   tris.append([(*v[j][:3],0,*(v[j][3:5] if len(v[j])>=5 else (v[j][uv[0]]*14,v[j][uv[1]]*6)),*((v[j][5],)*3 if len(v[j])>=6 else (200,)*3),255)for j in q])
 def tube(sections):
  def ring(q):
   z,y,rx,ry,kind=q
   if kind=='mouth':
    corners=[(-60,y),(-80,y+20),(-80,y+120),(-40,y+160),(40,y+160),(80,y+120),(80,y+20),(60,y)]
   elif kind=='native':
    corners=[(-30.24,y),(-40.32,y+14),(-40.32,y+84),(-20.16,y+112),(20.16,y+112),(40.32,y+84),(40.32,y+14),(30.24,y)]
   else:
    return [(x,Y,z)for x,Y in oval(y,rx,ry)]
   result=[]
   for a,b in zip(corners,corners[1:]+corners[:1]):
    result.extend([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z)for t in(0,.25,.5,.75)])
   return result
  rings=[]
  for s,t in zip(sections,sections[1:]):
   aa,bb=ring(s),ring(t)
   steps=max(2,round(abs(s[0]-t[0])/20))
   for j in range(steps):
    f=j/steps;smooth=f*f*(3-2*f)
    rings.append([tuple(a[k]+(b[k]-a[k])*(f if k==2 else smooth)for k in range(3))for a,b in zip(aa,bb)])
  rings.append(ring(sections[-1]))
  native_u=[1234,1326,1687,1897,2199,2409,2770,2862,3282]
  u=[a+(b-a)*t for a,b in zip(native_u,native_u[1:]) for t in(0,.25,.5,.75)]+[native_u[-1]]
  end_z=sections[-1][0]
  def textured(p,j):
   shade=174+(200-174)*min(1,max(0,(430-p[2])/110)) if idx==0 and sections[0][0]==430 else 200
   return (*p,u[j],751+(p[2]-end_z)*6,shade)
  for aa,bb in zip(rings,rings[1:]):
   for j in range(RING_SIZE):quad([textured(aa[j],j),textured(bb[j],j),textured(bb[(j+1)%RING_SIZE],j+1),textured(aa[(j+1)%RING_SIZE],j+1)])
 def neck(k):
  z=-600*k;y=-320-40*k
  tube([(z-250,y,50,60,'oval'),(z-325,y,50,60,'oval'),(z-365,y+8,38,58,'oval'),(z-415,y+18,38,58,'oval'),(z-470.4,y+18,40,60,'native')])
 if idx<2:neck(idx)
 if idx>0:neck(idx-1)
 if idx==0:
  tube([(430,-200,80,80,'mouth'),(330,-226,58,66,'oval'),(220,-254,46,62,'oval'),(129.6,-262,40,60,'native')])
  dl,mf=restore(room,mouthRoom,mouthScene);faces.extend(mf)
 else:dl=0
 calls=[(0xda380003,segment_ptr(3,append(room,write_matrix([[int(i==j)for j in range(4)]for i in range(4)]),16)))]
 calls +=[struct.unpack_from('>2I',room,at)for at in range(0x6e0,0x790,8)];calls.extend([(0xd9000000,0x00a00005),(0xe3000a01,0),(0xfc121824,0xff33ffff),(0xe200001c,0x00552078)])
 for vv,tt in batches(tris):
  addr=segment_ptr(3,append(room,b''.join(struct.pack('>3hH2h4B',*v)for v in vv),16));calls.append((0x01000000|(len(vv)<<12)|(len(vv)<<1),addr))
  for i in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[i]),tri_bits(*tt[i+1]))if i+1<len(tt)else(0x05000000|tri_bits(*tt[i]),0))
 if dl:calls.extend([(0xe7000000,0),(0xe3000a01,0x00100000),(0xde000000,dl)])
 calls.append((0xdf000000,0));return segment_ptr(3,append(room,b''.join(struct.pack('>2I',*v)for v in calls),8)),faces
def valve(room,k):
 floor=-311.72-40*k;z=-370-600*k;profile=oval(floor,38,58)
 centre=(0,round(floor+49),z-6,0,500,450,150,150,150,255)
 points=[(round(x),round(y),z,0,round((x+50)*10),round((y-floor)*8),200,200,200,255)for x,y in profile]
 triangles=[[centre,a,b]for a,b in zip(points,points[1:]+points[:1])]
 calls=[(0xe7000000,0),(0xda380003,segment_ptr(3,append(room,write_matrix([[int(i==j)for j in range(4)]for i in range(4)]),16)))]
 calls +=[struct.unpack_from('>2I',room,at)for at in range(0x6e0,0x790,8)if room[at]!=0xfa]
 calls.extend([(0xd9000000,0x00a00005),(0xe3000a01,0),(0xfc119623,0xff2fffff),(0xe200001c,0x005049d8)])
 for vv,tt in batches(triangles):
  address=segment_ptr(3,append(room,b''.join(struct.pack('>3hH2h4B',*v)for v in vv),16));calls.append((0x01000000|(len(vv)<<12)|(len(vv)<<1),address))
  for i in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[i]),tri_bits(*tt[i+1]))if i+1<len(tt)else(0x05000000|tri_bits(*tt[i]),0))
 calls.append((0xdf000000,0));return segment_ptr(3,append(room,b''.join(struct.pack('>2I',*v)for v in calls),8))
for idx in range(3):
 room=bytearray((P/'oot-room9.bin').read_bytes());root,poses,stats=bake_serial(room,idx);frames.extend(poses);allfaces.extend(collision_faces(source,idx));print('original room',idx,stats['triangles'],'rear faces',stats['rearTriangles'])
 dl,faces=corridor(room,idx);allfaces.extend(faces)
 caps.extend([valve(room,k)if idx in(k,k+1)else 0 for k in range(2)])
 skin=segment_ptr(3,append(room,struct.pack('>8I',0xdb060034,0,0xde000000,root,0xdb060034,0,0xdf000000,0),8));bodies.append(skin)
 dl=segment_ptr(3,append(room,struct.pack('>6I',0xde000000,skin,0xde000000,dl,0xdf000000,0),8))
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
code,sym=object_text(P/'actor.o');ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,raw[prof-base:prof-base+32],16);info=append(data,struct.pack('>55I',*frames,*propDL)+script+bytes(2)+struct.pack('>2I2H',musicRom,len(seq),*(n&255 for n in ids))+struct.pack('>3I',*bodies)+struct.pack('>6I',*caps),16)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,0x164,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));vr=place(b,1583,data);struct.pack_into('>8I',b.code,ent,*vr,base,base+len(data),0,base+profile,0,0)
from build_quest import write_core_and_bank
write_core_and_bank(b,bankout);romio.repair_checksum(b.r.data);Path(sys.argv[2]).write_bytes(b.r.data);print(json.dumps({'roomBytes':[(P/f'room{i}.bin').stat().st_size for i in range(3)],'hints':ids,'sequenceBytes':len(seq),'romSHA256':hashlib.sha256(b.r.data).hexdigest()},indent=2))
