"""Add the supplied pastel Pikmin, its two encounters, rig and native dialogue."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
from collections import defaultdict
import sys,json,hashlib,subprocess,re
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'pikmin'),str(T/'layton'),str(T/'brundle-labor'),str(T/'doctor')]
from build_native import Builder,append,headers,get_command,write_scene,romio
from reader import place
from build import object_text
from build_quest import write_core_and_bank
from quest_dialogue import encode
from spatial import Collision
import mesh
source,rig,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(source.read_bytes());model=json.loads((rig/'rigged.json').read_text());groups=defaultdict(list)
for part in model['parts']:groups[('Eye',str(rig/part['texture']))]+=part['triangles']
raw,display,report=mesh.convert(groups,True,shared_joints=False,bone_count=len(model['bones']));poses=bytearray()
for mode in('Idle','Walk','Talk'):
 for frame in model['animations'][mode]:
  for matrix in frame:
   for col in range(4):
    for row in range(3):poses+=pack('>h',round(matrix[row][col]*(16384 if col<3 else 16)))
pose=append(raw,poses,16);bank,table=b.r.read(41),b.r.read(46);messages={}
for at in range(0,len(table)-8,8):
 tid,kind,s,end=u('>HHI4xI',table,at)
 if tid==0xffff:break
 messages[tid]=(kind,bytes(bank[s&0xffffff:end&0xffffff]))
ids=[n for n in range(0x2f00,0x3000)if n not in messages][:2]
texts=["Heyy, äh, weißt du zufällig wo hier der nächste Dungeon ist? Ich bin mir da selbst nicht so sicher.","Fick mich hart, Alter. Ich kletter doch hier jetzt nicht den ganzen weiten Weg zum Dungeon hoch. Was erwarten die denn bitte von mir? Ich bin doch nicht blöd, ey!"]
font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];widths=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
def wrap(text):
 rows=[];line=b''
 for word in encode(text).split():
  cand=line+(b' 'if line else b'')+word
  if sum(widths[c-32]for c in cand)<=218:line=cand
  else:rows.append(line);line=word
 if line:rows.append(line)
 return rows
add={}
for tid,text in zip(ids,texts):
 # Sentence boundaries remain intact across textbox pages wherever possible.
 pages=[];lines=[]
 for sentence in re.split(r'(?<=[.!?]) +',text):
  row=wrap(sentence)
  if len(lines)+len(row)>4 and lines:pages.append(b'\x11'.join(lines));lines=[]
  assert len(row)<=4;lines+=row
 if lines:pages.append(b'\x11'.join(lines))
 add[tid]=(0,messages[0x2937][1][:11]+b'\x10'.join(pages)+b'\x19\xbf')
content=bytearray();index=bytearray();ordered=[]
for key,value in messages.items():
 if key==0xfffc:ordered+=list(add.items())
 ordered.append((key,value))
for key,(kind,msg)in ordered:
 index+=pack('>HHI',key,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
for off,opcode,which in((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 val=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
 assert u('>I',b.code,off)[0]==opcode|val(before[which]);pack_into('>I',b.code,off,opcode|val(after[which]))
obj=out/'actor.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'pastel-pikmin/actor.c')],check=True)
code,symbol=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,bytes(32),16);info=append(data,bytes(84),16);scripts=[append(data,pack('>BH',14,tid)+bytes([12,18,16]),4)for tid in ids];mat=append(data,raw,16);pack_into('>4I',data,info,mat-info,display,pose,len(model['bones']));pack_into('>2I',data,info+16,*[s-info for s in scripts]);pack_into('>2H',data,info+24,*ids);pack_into('>3I',data,info+28,*[len(model['animations'][n])for n in('Idle','Walk','Talk')]);collider=bytearray(b.r.read(281)[0xe70:0xe9c]);pack_into('>3h',collider,32,7,19,0);data[info+40:info+84]=collider
base=0x80d70000;actor=0x4b;entry=0x109b20+actor*32;assert b.code[entry:entry+32]==bytes(32)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;delta=info-origin-16;assert -32768<=delta<32768;target=160+symbol[name];pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
size=0x1e0+2*len(model['bones'])*64;pack_into('>HBBIHHI4I',data,profile,actor,4,0,0x19,1,0,size,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+pack('>I',len(ft)+4))
# One uncompressed DMA container can hold independently loadable overlays.
# Retain the helper's exact original file and relocation footer as its subrange.
slot=8;old=b.r.read(slot);oldv=b.r.entries[slot][:2];container=bytearray(old);offset=append(container,data,16);vr=place(b,slot,container,compress=False);helper=0x109b20+0x45*32;assert u('>2I',b.code,helper)==oldv;pack_into('>2I',b.code,helper,vr[0],vr[0]+len(old));pack_into('>8I',b.code,entry,vr[0]+offset,vr[0]+offset+len(data),base,base+len(data),0,base+profile,0,0)
placements=[]
for encounter,(ident,room,pos,yaw)in enumerate([(0x4b,0,(120,0,120),0),(0x58,0,(-60,-3000,2740),16384)]):
 v=u('>2I',b.code,0x11e980+ident*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss));col=Collision(s);x,y,z=pos;assert col.safe(x,y,z,room);_,_,rp=get_command(s,0,4);rv=u('>2I',s,rp+room*8);rs=next(i for i,e in enumerate(b.r.entries)if e[:2]==rv);r=bytearray(b.r.read(rs));encoded=((round(yaw*360/65536)%360)<<7)|127;encoded=(encoded+32768)%65536-32768;extra=pack('>H6hH',actor,x,y,z,7,encoded,127,encounter);lists={}
 for at,op,n,ptr in list(headers(r,3)):
  if op!=1:continue
  p=ptr&0xffffff
  if p not in lists:lists[p]=append(r,r[p:p+n*16]+extra,4)
  r[at+1]=n+1;pack_into('>I',r,at+4,0x03000000|lists[p])
 pack_into('>2I',s,rp+room*8,*place(b,rs,r));write_scene(b,ident,place(b,ss,s));placements.append({'scene':ident,'sceneSlot':ss,'room':room,'roomSlot':rs,'position':pos,'yaw':yaw,'dialogueId':ids[encounter]})
write_core_and_bank(b,content);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data);report.update(heightWorld=26.25,bones=len(model['bones']),instanceBytes=size,overlayBytes=len(data),profile=profile,info=info,progressFlag='WEEKEVENTREG_99_40',dialogue=texts,textIds=ids,placements=placements,sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),targetSHA256=hashlib.sha256(b.r.data).hexdigest());(out/'build.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps(report,indent=2,ensure_ascii=False))
