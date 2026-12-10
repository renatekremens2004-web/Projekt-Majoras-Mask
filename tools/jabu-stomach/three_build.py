"""Three compact original OoT stomach pouches, streamed through native En_Holl doors."""
from pathlib import Path
import sys,struct,json,re,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'jabu-stomach'),str(T/'layton')]
from reader import *
from install import *
from original_room import write_matrix
from helpers import batches,tri_bits
from mouth import restore
from quest_dialogue import text_body
from build import object_text
P=Path(sys.argv[3]);b=Builder(Path(sys.argv[1]).read_bytes());mouthRoom=(P/'mouth-room.bin').read_bytes();mouthScene=(P/'mouth-scene.bin').read_bytes();source=(P/'oot-scene.bin').read_bytes();props=json.loads((P/'props-original.json').read_text());props.update(json.loads((P/'props.json').read_text()))
allfaces=[];frames=[];propDL=[0]*7;rooms=[]
def corridor(room,idx):
 faces=[];tris=[]
 def quad(v):
  v=[tuple(round(n) for n in p)for p in v];faces.append((0,v));tris.extend([[(*v[j],0,v[j][0]*5,v[j][2]*5,170,114,127,255) for j in q] for q in((0,1,2),(0,2,3))])
 # Straight rectangular trunk, branch junction has explicit open walls.
 cx=idx*500;floor=lambda x:-262-.08*x
 lo=-36 if idx==0 else cx-350;hi=cx+350 if idx<2 else cx+36
 bounds=sorted(set([lo,hi,cx-36,cx+36])&set([lo,hi,cx-36,cx+36]))
 bounds=[x for x in bounds if lo<=x<=hi]
 for a,c in zip(bounds,bounds[1:]):
  ya,yc=floor(a),floor(c);quad([(a,ya,276),(c,yc,276),(c,yc,204),(a,ya,204)]);quad([(a,ya+64,204),(c,yc+64,204),(c,yc+64,276),(a,ya+64,276)])
  # north wall opens to mouth only in first junction
  if idx!=0 or a>=36:quad([(a,ya,276),(a,ya+64,276),(c,yc+64,276),(c,yc,276)])
  if c<=cx-36 or a>=cx+36:quad([(a,ya,204),(c,yc,204),(c,yc+64,204),(a,ya+64,204)])
 # End caps only at the two ends of the full trunk.
 if idx==0:quad([(lo,floor(lo),204),(lo,floor(lo)+64,204),(lo,floor(lo)+64,276),(lo,floor(lo),276)])
 if idx==2:quad([(hi,floor(hi),276),(hi,floor(hi)+64,276),(hi,floor(hi)+64,204),(hi,floor(hi),204)])
 def tube(sections):
  # octagonal ring; clockwise from left floor, exact reverse shared endpoints.
  for s,t in zip(sections,sections[1:]):
   def ring(q):
    z,y,w,h=q
    if z==430:return[(-60,y,z),(-80,y+20,z),(-80,y+120,z),(-40,y+160,z),(40,y+160,z),(80,y+120,z),(80,y+20,z),(60,y,z)]
    return[(cx-w,y,z),(cx-w,y+h*.35,z),(cx-w*.7,y+h*.82,z),(cx-w*.3,y+h,z),(cx+w*.3,y+h,z),(cx+w*.7,y+h*.82,z),(cx+w,y+h*.35,z),(cx+w,y,z)]
   ar,br=ring(s),ring(t)
   quad([ar[0],ar[7],br[7],br[0]])
   for j in range(7):quad([ar[j],br[j],br[j+1],ar[j+1]])
 tube([(204,-262-40*idx,36,64),(170,-262-40*idx,36,64),(130,-262-40*idx,40,82)])
 if idx==0:
  # Original restored mouth joint to the child-size valve.
  tube([(430,-200,60,160),(350,-217,46,100),(276,-262,36,64)])
  dl,mf=restore(room,mouthRoom,mouthScene);faces.extend(mf)
 else:dl=0
 calls=[(0xda380003,segment_ptr(3,append(room,write_matrix([[int(i==j)for j in range(4)]for i in range(4)]),16)))]
 calls +=[struct.unpack_from('>2I',room,at)for at in range(0x6e0,0x790,8)];calls.append((0xd9fdffff,0))
 for vv,tt in batches(tris):
  addr=segment_ptr(3,append(room,b''.join(struct.pack('>3hH2h4B',*v)for v in vv),16));calls.append((0x01000000|(len(vv)<<12)|(len(vv)<<1),addr))
  for i in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[i]),tri_bits(*tt[i+1]))if i+1<len(tt)else(0x05000000|tri_bits(*tt[i]),0))
 if dl:calls.append((0xde000000,dl))
 calls.append((0xdf000000,0));return segment_ptr(3,append(room,b''.join(struct.pack('>2I',*v)for v in calls),8)),faces
for idx in range(3):
 room=bytearray((P/'oot-room9.bin').read_bytes());post=[[.72,0,0,0],[0,1,0,0],[0,0,.72,0],[idx*500,-idx*40,0,1]];frames.extend(adapt_display(room,post,(idx*500,-320-idx*40,-72)))
 for kind,face in collision(source):allfaces.append((0,[(round(x*.72)+500*idx,y-40*idx,round(z*.72))for x,y,z in face]))
 dl,faces=corridor(room,idx);allfaces.extend(faces)
 names=[('raab',0),('squid',1),('tv',4)]if idx==0 else [('skeleton',2),('woody',5)]if idx==1 else[('bones',3)]
 for name,j in names:propDL[j]=segment_ptr(3,model(room,props[name],{}))
 display=append(room,struct.pack('>2I',dl,0),8);shape=append(room,struct.pack('>BB2xII',0,1,segment_ptr(3,display),segment_ptr(3,display+8)))
 entries=[(idx,0,0,0,0)]
 if idx==0:entries +=[(31,0,0,0,0),(8,43,-320,-134,0),(9,-55,-320,-118,20),(12,-110,-320,-75,90)]
 if idx==1:entries +=[(10,543,-360,-134,0),(13,420,-360,-140,20)]
 if idx==2:entries +=[(11,1043,-400,-134,0)]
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
scene=build_scene(mouthScene,rooms[0],allfaces,source);roomlist=append(scene,b''.join(struct.pack('>2I',*r)for r in rooms));trans=append(scene,b''.join(struct.pack('>bBbBH3hhH',i,0,i+1,0,0x18,250+500*i,-255-40*i,240,(90<<7)|127,0x100)for i in range(2)))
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
code,sym=object_text(P/'actor.o');ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,raw[prof-base:prof-base+32],16);info=append(data,struct.pack('>55I',*frames,*propDL)+script+bytes(2)+struct.pack('>2I2H',musicRom,len(seq),*(n&255 for n in ids)),16)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,0x164,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));vr=place(b,1583,data);struct.pack_into('>8I',b.code,ent,*vr,base,base+len(data),0,base+profile,0,0)
from build_quest import write_core_and_bank
write_core_and_bank(b,bankout);romio.repair_checksum(b.r.data);Path(sys.argv[2]).write_bytes(b.r.data);print(json.dumps({'roomBytes':[(P/f'room{i}.bin').stat().st_size for i in range(3)],'hints':ids,'sequenceBytes':len(seq),'romSHA256':hashlib.sha256(b.r.data).hexdigest()},indent=2))
