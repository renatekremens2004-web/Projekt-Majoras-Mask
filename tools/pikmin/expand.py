"""Per-temple Pikmin banks, loaded once into a bounded shared buffer."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
from collections import defaultdict
import sys,json,hashlib,subprocess,math
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor'),str(T/'doctor')]
from build_native import Builder,append,get_command,headers,write_scene,romio
from reader import place,add_page
from build import object_text
import mesh
src,rig,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());models={}
for m in json.loads((rig/'rigged.json').read_text()):
 groups=defaultdict(list)
 for part in m['parts']:groups[('Eye',str(rig/part['texture']))]+=part['triangles']
 data,display,report=mesh.convert(groups,True,shared_joints=False,bone_count=8);poses=bytearray()
 for frame in m['poses']:
  for matrix in frame:
   for col in range(4):
    for row in range(3):poses+=pack('>h',round(matrix[row][col]*(16384 if col<3 else 16)))
 pose=append(data,poses,16);models[m['color']]=(data,display,pose,int(m['flying']),report)
arrangements=[['Red','Purple','White','Mushroom'],['Rock','Ice','Red'],['Blue','Yellow','Red'],['Pink','Glow','Red']];banks=[];reserved=len(b.r.entries)
for order in arrangements:
 raw=bytearray((4+len(order)*16+15)&~15)
 for j,name in enumerate(order):
  data,display,pose,flags,report=models[name];at=append(raw,data,16);pack_into('>4I',raw,4+j*16,at,display,pose,flags)
 pack_into('>I',raw,0,len(raw));rom,size=add_page(b,raw);banks.append({'order':order,'rawBytes':len(raw),'rom':rom,'storedBytes':size});(out/('bank-'+str(len(banks)-1)+'.bin')).write_bytes(raw)
# Temporary stream reservations are not DMA-table rows.
b.r.entries=b.r.entries[:reserved]
obj=out/'actor.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'pikmin/expanded_actor.c')],check=True)
code,symbol=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,bytes(32),16);info=append(data,bytes(84),16)
for j,bank in enumerate(banks):pack_into('>2I',data,info+8+j*8,bank['rom'],bank['storedBytes'])
collider=bytearray(b.r.read(281)[0xe70:0xe9c]);pack_into('>3h',collider,32,6,14,0);data[info+40:info+84]=collider
base=0x80d40000;actor=0x45;entry=0x109b20+actor*32;oldEntry=u('>8I',b.code,entry);assert oldEntry[2]==base
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;delta=info-origin-16;assert -32768<=delta<32768;target=160+symbol[name];pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
pack_into('>HBBIHHI4I',data,profile,actor,6,0,0x30,1,0,0x5d0,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));bss=(max(x['rawBytes']for x in banks)+15)&~15;ft=pack('>9I',ts,len(data)-ts,0,bss,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);buffer=len(data)+len(ft)+4;pack_into('>I',data,info,buffer-info);data+=ft+pack('>I',len(ft)+4);slot=8;vr=place(b,slot,data);pack_into('>8I',b.code,entry,*vr,base,base+len(data)+bss,0,base+profile,0,0)

from spatial import Collision

scenes=[(0x1b,[0,1,3,9]),(0x21,[0,2,5,7]),(0x49,[0,2,8,12]),(0x16,[1,2,7,9]),(0x18,[0,1,8,11])];placements=[]
for ident,rooms in scenes:
 v=u('>2I',b.code,0x11e980+ident*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss));col=Collision(s);_,rn,rp=get_command(s,0,4)
 targets=rooms+([5,7]if ident==0x1b else[])
 for room in targets:
  old=u('>2I',s,rp+room*8);rs=next(i for i,e in enumerate(b.r.entries)if e[:2]==old);r=bytearray(b.r.read(rs));_,n,ap=get_command(r,0,1);actors=[u('>H6hH',r,ap+j*16)for j in range(n)];existing=[a for a in actors if (a[0]&0x7ff)==actor];enemy=ident==0x1b and room in(5,7)
  if existing and not enemy:x,y,z=existing[0][1:4];x+=4;z+=3
  else:
   anchors=sorted((a for a in actors if(a[0]&0x7ff)not in(actor,0x174)),key=lambda a:0 if(a[0]&0x7ff)==0xe else 1 if(a[0]&0x7ff)in(0x82,0x11f)else 2);hits=[]
   for rank,a in enumerate(anchors[:12]):
    ax,ay,az=a[1:4]
    for dx in range(-90,91,30):
     for dz in range(-90,91,30):
      if dx*dx+dz*dz<900:continue
      xx,zz=ax+dx,az+dz;yy=col.floor(xx,zz,ay)
      if yy is None or abs(yy-ay)>100:continue
      if col.safe(xx,yy,zz,room):hits.append((rank*100000+dx*dx+dz*dz+abs(yy-ay)*100,xx,round(yy),zz))
   assert hits,('no safe placement',hex(ident),room)
   _,x,y,z=min(hits)
  assert col.safe(x,y,z,room),('unsafe centre',hex(ident),room,x,y,z)
  extra=pack('>H6hH',actor,x,y,z,7,127,127,0x8003)if enemy else b''.join(pack('>H6hH',actor,x+dx,y,z+dz,7,127,127,j)for j,(dx,dz)in enumerate([(-4,-3),(4,-3),(0,4)]))
  lists={}
  for at,op,nn,ptr in list(headers(r,3)):
   if op!=1:continue
   p=ptr&0xffffff
   if p not in lists:
    keep=b''.join(r[p+j*16:p+(j+1)*16]for j in range(nn)if u('>H',r,p+j*16)[0]&0x7ff!=actor);lists[p]=(append(r,keep+extra,4),len(keep)//16+len(extra)//16)
   new,count=lists[p];r[at+1]=count;pack_into('>I',r,at+4,0x03000000|new)
  pack_into('>2I',s,rp+room*8,*place(b,rs,r));placements.append({'scene':ident,'sceneSlot':ss,'room':room,'slot':rs,'position':[x,y,z],'enemy':enemy,'models':['Mushroom']if enemy else arrangements[0 if ident==0x1b else 1 if ident==0x21 else 2 if ident==0x49 else 3][:3]})
 write_scene(b,ident,place(b,ss,s))
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data);report={'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'banks':banks,'overlayFileBytes':len(data),'sharedResidentBuffer':bss,'maxOverlayResident':len(data)+bss,'perInstance':0x5d0,'profile':profile,'info':info,'symbols':symbol,'models':{k:v[4]for k,v in models.items()},'placements':placements,'count':sum(1 if p['enemy']else 3 for p in placements)};(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
