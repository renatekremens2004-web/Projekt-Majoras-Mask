from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,re,subprocess,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'brundle-labor'),str(T/'layton'),str(T/'doctor')]
from build_native import Builder,append,romio
from reader import place
from build import object_text
from build_quest import write_core_and_bank
from quest_dialogue import encode

def messages(b):
 bank,table=b.r.read(41),b.r.read(46);raw={}
 for at in range(0,len(table)-8,8):
  tid,kind,s,end=u('>HHI4xI',table,at)
  if tid==0xffff:break
  raw[tid]=(kind,bytes(bank[s&0xffffff:end&0xffffff]))
 ids=[n for n in range(0x2f00,0x3000)if n not in raw][:2];assert len(ids)==2
 font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];widths=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
 def wrap(text):
  rows=[b'']
  for w in encode(text).split():
   line=rows[-1]+(b' 'if rows[-1]else b'')+w
   if sum(widths[c-32]for c in line)<=218:rows[-1]=line
   else:rows.append(w)
  assert len(rows)<=4,rows
  return b'\x11'.join(rows)
 pages=['Wawario!','WAWARIO!!','Ich spring heute für Mario ein. Deshalb sind alle Getränke heute um 50% billiger. Das ist der Wawario Rabat!',"IT'S A GOOOO!!!"]
 speech=b'\x10'.join(map(wrap,pages))
 old=raw[0x2b0a][1];choice=old[old.index(b'\x02\xc2'):].rstrip(b'\0')
 add={ids[0]:(0,old[:11]+speech+b'\x11'+choice)}
 menu=raw[0x2b0b][1];assert menu[5:9]==pack('>2H',20,200)
 menu=menu[:5]+pack('>2H',10,100)+menu[9:];menu=menu.replace(b'20 Rubine',b'10 Rubine').replace(b'200 Rubine',b'100 Rubine');add[ids[1]]=(0,menu)
 content=bytearray();index=bytearray();ordered=[]
 for tid,value in raw.items():
  if tid==0xfffc:ordered.extend(add.items())
  ordered.append((tid,value))
 for tid,(kind,msg)in ordered:
  index+=pack('>HHI',tid,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
 index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
 for off,opcode,which in((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
  val=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
  assert u('>I',b.code,off)[0]==opcode|val(before[which]);pack_into('>I',b.code,off,opcode|val(after[which]))
 return ids,content

src,model,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());ids,bank=messages(b)
obj=out/'actor.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'wawario/actor.c')],check=True)
text,symbols=object_text(obj);entry=0x109b20+0x263*32;v=u('>8I',b.code,entry);slot=next(i for i,e in enumerate(b.r.entries)if e[:2]==v[:2]);old=b.r.read(slot);footer=len(old)-u('>I',old,len(old)-4)[0];ts,ds,rs,bs,nr=u('>5I',old,footer);records=old[footer+20:footer+20+nr*4];pr=v[5]-v[2];orig=u('>4I',old,pr+16);scripts=[i for i in range(len(old))if old[i:i+3]==b'\x0e\x2b\x0a'];assert len(scripts)==2;s=scripts[0]
assert u('>H',old,s+0x20)[0]==20 and u('>H',old,s+0x28)[0]==200
assert u('>h',old,s+0x3e)[0]==-200 and u('>h',old,s+0x4d)[0]==-20
raw=bytearray(old[:footer]);raw.extend(bytes(v[3]-v[2]-len(raw)));wrappers=append(raw,bytes(80),16);helper=append(raw,text,16);info=append(raw,bytes(36),16);meshAt=append(raw,(model/'mesh.bin').read_bytes(),16);state=append(raw,bytes(2*16*64),16);m=json.loads((model/'mesh.json').read_text());pack_into('>8I2H',raw,info,info,orig[2]-v[2],orig[3]-v[2],s,meshAt,m['display'],m['poseOffset'],state,*ids)
for j,name in enumerate(('update','draw')):
 origin=wrappers+j*40;delta=info-origin-16;target=helper+symbols[name];assert -32768<=delta<32768;pack_into('>10I',raw,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
pack_into('>2I',raw,pr+24,v[2]+wrappers,v[2]+wrappers+40);ft=pack('>5I',ts,ds,len(raw)-ts-ds,0,nr)+records;ft+=bytes(-(len(ft)+4)%16);raw+=ft+pack('>I',len(ft)+4);vr=place(b,slot,raw);pack_into('>2I',b.code,entry,*vr);pack_into('>I',b.code,entry+12,v[2]+len(raw));write_core_and_bank(b,bank);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data)
report={'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'actor':0x263,'slot':slot,'messages':ids,'script':s,'info':info,'wrappers':wrappers,'symbols':symbols,'helper':helper,'model':m,'overlayBytesBefore':len(old),'overlayBytesAfter':len(raw),'discount':50,'milk':10,'chateau':100,'day':2,'language':'German','preservesOtherDays':True};(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
