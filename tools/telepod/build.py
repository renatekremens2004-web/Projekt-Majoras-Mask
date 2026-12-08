"""Add the interactive Telepod to the current Doctor correction-3 ROM."""
from pathlib import Path
import sys,json,math,hashlib
from struct import pack,pack_into,unpack_from
from collections import defaultdict
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'doctor'),str(HERE.parent/'joko-klaas')]
from build import Builder,object_text
import mesh,romio
from helpers import headers
import importlib.util
spec=importlib.util.spec_from_file_location('podroom',HERE/'room.py');room=importlib.util.module_from_spec(spec);spec.loader.exec_module(room)

def mat(raw):
 values=[round(raw[r][c]*65536)for c in range(4)for r in range(4)]
 return pack('>16H',*[(v>>16)&65535 for v in values])+pack('>16H',*[v&65535 for v in values])

def build(src,assets,out):
 out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());r=b.r
 assert hashlib.sha256(b.source).hexdigest()=='9f41bc8e2178e907db0f63284532337c1a3dd9979c0c01c883f532e8aa5c85fc'
 pod=json.loads((assets/'pod.json').read_text());fly=json.loads((assets/'fly.json').read_text());groups=defaultdict(list)
 # Bake directional cavity shading into a tiny palette atlas. Mechanical
 # ribs retain contrast under the room's soft ambient N64 lighting.
 colors=[];solid=[]
 for name,tri in pod['triangles']:
  col=pod['palette'][name]
  if 'provenance'not in pod and col==[70,183,73]:col=[90,98,103]
  if 'provenance'not in pod and name=='Material_0_003':col=[115,122,128]
  n=[sum(p[k]for p in tri)/3 for k in range(5,8)]
  shade=round(max(.35,min(1,.55+.45*(n[1]*.8+n[2]*.3-n[0]*.5)))*5)/5
  if 'provenance'in pod:
   # Approximate the supplied shader under the N64 room's low ambient light.
   # Original shader colours and roughness supply this material bake.
   length=max(1e-8,sum(v*v for v in n)**.5);nn=[v/length for v in n]
   diffuse=max(0,nn[0]*-.45+nn[1]*.8+nn[2]*.4)
   factor=round((.8+.8*diffuse)*5)/5
   roughness=pod['provenance']['materials'][name].get('roughness',.1)
   spec=round(max(0,nn[0]*.2+nn[1]*.8+nn[2]*.5656854)**10*14*(1-roughness)**3)*8
   kind=pod['provenance']['materials'][name]['node']
   if kind=='EMISSION':factor=1;spec=0
   if kind=='BSDF_GLASS':spec=0
   color=tuple(min(255,max(0,round((c*factor+spec)/8)*8))for c in col)
  else:color=tuple(round(c*shade)for c in col)
  if color not in colors:colors.append(color)
  solid.append((colors.index(color),tri))
 assert len(colors)<=256
 atlasSide=64 if len(colors)>64 else 32;swatches=atlasSide//4
 atlas=Image.new('RGB',(atlasSide,atlasSide))
 for j,c in enumerate(colors):
  for y in range(j//swatches*4,j//swatches*4+4):
   for x in range(j%swatches*4,j%swatches*4+4):atlas.putpixel((x,y),c)
 path=assets/'metal-palette.png';atlas.save(path)
 for j,tri in solid:
  uv=((j%swatches*4+2)/atlasSide,(j//swatches*4+2)/atlasSide)
  groups[('Eye'if atlasSide==32 else 'Palette',str(path))].append([tuple([*uv,*p[2:8],*[int(k==p[8])for k in range(20)]])for p in tri])
 tex=assets/'fly.jpg'
 if not tex.exists():raise FileNotFoundError(tex)
 for name,tri in fly['triangles']:
  groups[('Head',str(tex))].append([tuple(p[:8]+[int(j==7)for j in range(20)])for p in tri])
 geometry,dl,report=mesh.convert(groups,True,shared_joints=False);poseoff=(len(geometry)+15)&~15;geometry.extend(bytes(poseoff-len(geometry)))
 verts=[p[2:5]for _,t in fly['triangles']for p in t];bounds=[]
 for frame in range(98):
  pose=pod['poses'][min(frame,48)];alpha=max(0,(frame-49)/48);smooth=alpha*alpha*(3-2*alpha);theta=-math.pi/2*(1-smooth);c,s=math.cos(theta),math.sin(theta)
  y=-min(c*y-s*z for x,y,z in verts)+(5*(1-smooth))*16
  z=(12+60*smooth)*16
  f=[[1,0,0,0],[0,c,-s,y],[0,s,c,z],[0,0,0,1]]
  for m in pose+[f]:geometry.extend(mat(m))
  bounds.append({'frame':frame,'flyMinY':min(c*y0-s*z0+y for x,y0,z0 in verts)/16,'flyZ':z/16})
 text,symbols=object_text(HERE/'actor.o');textend=(160+len(text)+15)&~15;data=bytearray(textend);data[160:160+len(text)]=text
 def add(raw):data.extend(bytes(-len(data)%16));o=len(data);data.extend(raw);return o
 profile=add(bytes(32));info=add(bytes(20));collider=bytearray(r.read(281)[0xe70:0xe9c]);pack_into('>hh',collider,32,45,105);co=add(collider);geo=add(geometry)
 pack_into('>iIIiHH',data,info,geo-info,dl,poseoff,co-info,0x2fff,0)
 base=0x80e00000;actor=0x30;slot=1571
 for idx,name in enumerate(['init','destroy','update','draw']):
  off=idx*40;delta=info-(off+16);target=160+symbols[name]
  words=[0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(delta&65535),0x04110000|((target-(off+24))//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020]
  pack_into('>10I',data,off,*words)
 pack_into('>HBBIHHI4I',data,profile,actor,6,0,0x19,1,0,0x5c0,*(base+i*40 for i in range(4)))
 data.extend(bytes(-len(data)%16));rel=[0x82000000|(profile-textend+j)for j in[16,20,24,28]];footer=pack('>9I',textend,len(data)-textend,0,0,4,*rel);footer+=bytes(-(len(footer)+4)%16);footer+=pack('>I',len(footer)+4);data.extend(footer)
 assert r.entries[slot][2]==0xffffffff
 try:vr=b.place(slot,data)
 except AssertionError as e:
  assert e.args[0][0]=='no verified free space',e
  spec=importlib.util.spec_from_file_location('podspace',HERE/'space.py');podspace=importlib.util.module_from_spec(spec);spec.loader.exec_module(podspace);make_room=podspace.make_room
  b.report['physicalRelocation']=make_room(b,e.args[0][2]);vr=b.place(slot,data)
 entry=0x109b20+actor*32;assert b.code[entry:entry+32]==bytes(32)
 pack_into('>8I',b.code,entry,*vr,base,base+len(data),0,base+profile,0,0)
 sc=bytearray(r.read(1172));rd=bytearray(r.read(1173));before=bytes(rd);removed=room.clear_zone(rd)
 for off,cmd,n,ptr in list(headers(rd)):
  if cmd==1:
   assert all((unpack_from('>H',rd,(ptr&0xffffff)+j*16)[0]&0xfff)!=actor for j in range(n))
   arr=rd[ptr&0xffffff:(ptr&0xffffff)+n*16];rd.extend(bytes(-len(rd)%16));at=len(rd);rd+=arr+pack('>H6hH',actor,85,0,60,7,(-128<<7)|127,127,0);pack_into('>BB2xI',rd,off,1,n+1,0x03000000|at)
 old=pack('>2I',*r.entries[1173][:2]);new=pack('>2I',*b.place(1173,rd));sc=bytearray(sc.replace(old,new))
 cp=next(ptr&0xffffff for _,cmd,n,ptr in headers(sc,2)if cmd==3);nv,vp,np,pp=unpack_from('>H2xIH2xI',sc,cp+12);v=[unpack_from('>3h',sc,(vp&0xffffff)+j*6)for j in range(nv)]
 keep=[];drop=[]
 for j in range(np):
  raw=sc[(pp&0xffffff)+j*16:(pp&0xffffff)+(j+1)*16];idx=unpack_from('>4H',raw)[1:];t=[v[k&8191]for k in idx]
  if room.in_bay(t):drop.append(j)
  else:keep.append(raw)
 sc.extend(bytes(-len(sc)%16));at=len(sc);sc+=b''.join(keep);pack_into('>H2xI',sc,cp+20,len(keep),0x02000000|at)
 vr=b.place(1172,sc);pack_into('>2I',b.code,0x11e980+0xd*16,*vr)
 b.report.update(actor=report|{'info':info,'symbols':symbols,'profile':profile,'base':base,'overlayBytes':len(data),'slot':slot,'poses':98,'bones':8},room={'removedTriangles':sum(e['triangles']for e in removed),'removedCommands':removed,'removedCollisionPolys':drop,'center':[85,0,60]},grounding=bounds)
 # Add one native inspection message; preserve every existing message byte.
 idx=r.read(46);bank=bytearray(r.read(41));content=bytearray();records=bytearray();newid=0x2fff;template=None;inserted=False
 for off in range(0,len(idx)-8,8):
  tid,kind,ptr,nextptr=unpack_from('>HHI4xI',idx,off)
  if tid==0xffff:break
  assert tid!=newid
  if tid==0x2937:template=bytes(bank[ptr&0xffffff:(ptr&0xffffff)+11])
  if tid==0xfffc:
   assert template
   body=template+b'Du '+bytes([0xa8])+b'ffnest die T'+bytes([0xac])+b'r.'+bytes([0x19,0xbf]);body=body.ljust((len(body)+3)&~3,b'\0')
   records+=pack('>HHI',newid,0,0x07000000|len(content));content+=body;inserted=True
  records+=pack('>HHI',tid,kind,0x07000000|len(content));content+=bank[ptr&0xffffff:nextptr&0xffffff]
 assert inserted;bank=content
 records+=pack('>HHI',0xffff,0,0x07000000|len(bank))
 oldv=r.entries[46][:2];newv=b.place(46,records,True,False);ref=0xb2c9c
 for off,val,before,opcode in[(ref-40,newv[0],oldv[0],0x3c070000),(ref+4,newv[0],oldv[0],0x24e70000),(ref-4,newv[1],oldv[1],0x3c0e0000),(ref,newv[1],oldv[1],0x25ce0000)]:
  expected=((before+0x8000)>>16)&65535 if opcode>>26==15 else before&65535;assert unpack_from('>I',b.code,off)[0]==opcode|expected
  pack_into('>I',b.code,off,opcode|((((val+0x8000)>>16)&65535)if opcode>>26==15 else val&65535))
 from yaz import encode as yaz
 packed=yaz(bytes(b.code));packed=packed.ljust((len(packed)+15)&~15,b'\0');bank=bank.ljust((len(bank)+15)&~15,b'\0')
 oldbank=r.entries[41];oldcore=r.entries[49];at=oldbank[2];newend=at+len(bank)+len(packed)
 for j,e in enumerate(r.entries):
  if j not in[41,49]and e[2]not in(0,0xffffffff):assert(e[3]or e[2]+e[1]-e[0])<=at or e[2]>=newend,(j,e)
 oldend=max(oldbank[2]+oldbank[1]-oldbank[0],oldcore[3]);assert newend<=len(r.data)
 r.data[at:max(oldend,newend)]=bytes(max(oldend,newend)-at);r.data[at:at+len(bank)]=bank;r.data[at+len(bank):newend]=packed
 b.entry(41,(oldbank[0],oldbank[0]+len(bank),at,0));b.entry(49,(*oldcore[:2],at+len(bank),newend))
 romio.repair_checksum(r.data);assert len(r.data)==len(b.source)==67108864
 (out/'test.z64').write_bytes(r.data);b.report['romSHA256']=hashlib.sha256(r.data).hexdigest();(out/'metadata.json').write_text(json.dumps(b.report,indent=2))
 print(json.dumps({k:v for k,v in b.report.items()if k!='grounding'},indent=2))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
