"""Extend the existing Wizrobe overlay; preserve native fights, rewards and flags."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,re,subprocess,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/p)for p in('layton','brundle-labor','doctor')]
from build_native import Builder,append,romio
from reader import place
from build import object_text
from quest_dialogue import encode
src,clips,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);b=Builder(src.read_bytes());m=json.loads(clips.read_text())
texts=["Haha!! Mach dich bereit vernichtet zu werden JAAAAA!!!","Oohh, du dachtest du hättest mich besiegt? Nein, niemals! Bereite dich auf eine Revanche vor. Und los geht's!","Naaa, du dachtest wohl du seist mich losgeworden, wie? Aber nicht mit mir, Freundchen! Bereite dich auf eine Abreibung vor, die sich gewaschen hat. HA!","Ene Mene Miste, du landest gleich in der Kiste. Denn ich vernichte dich diesmal. Alles klar? Dann kann's ja losgehen!","Du denkst du wirst diesen Schrein lebend verlassen? Nicht wenn ich noch ein Wörtchen mitzureden habe, und das habe ich! Bereite dich darauf vor verbrannt zu werden!"]
bank,table=b.r.read(41),b.r.read(46);messages={}
for at in range(0,len(table)-8,8):
 tid,kind,s,end=u('>HHI4xI',table,at)
 if tid==0xffff:break
 messages[tid]=(kind,bytes(bank[s&0xffffff:end&0xffffff]))
ids=[n for n in range(0x2f00,0x3000)if n not in messages][:5]
font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];width=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
def wrap(text):
 pages=[];lines=[]
 for sentence in re.split(r'(?<=[.!?]) +',text):
  rows=[];line=b''
  for word in encode(sentence).split():
   cand=line+(b' 'if line else b'')+word
   if sum(width[c-32]for c in cand)>218 and line:rows.append(line);line=word
   else:line=cand
  if line:rows.append(line)
  if len(lines)+len(rows)>4 and lines:pages.append(b'\x11'.join(lines));lines=[]
  assert len(rows)<=4
  lines+=rows
 if lines:pages.append(b'\x11'.join(lines))
 return b'\x10'.join(pages)
add={tid:(0,messages[0x2937][1][:1]+bytes([(messages[0x2937][1][1]&15)|0x30])+messages[0x2937][1][2:11]+wrap(text)+b'\x19\xbf')for tid,text in zip(ids,texts)}
content,index,ordered=bytearray(),bytearray(),[]
for key,value in messages.items():
 if key==0xfffc:ordered+=list(add.items())
 ordered.append((key,value))
for key,(kind,msg)in ordered:index+=pack('>HHI',key,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 value=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
 assert u('>I',b.code,off)[0]==opcode|value(before[which]);pack_into('>I',b.code,off,opcode|value(after[which]))
obj=out/'runtime.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'wizrobe/runtime.c')],check=True)
code,symbol=object_text(obj);ent=0x109b20+0x15d*32;vs,ve,base,end,_,profile,_,_=u('>8I',b.code,ent);slot=next(n for n,e in enumerate(b.r.entries)if e[:2]==(vs,ve));old=b.r.read(slot);fs=u('>I',old,len(old)-4)[0];footer=bytearray(old[-fs:]);ts,ds,rs,bs,nr=u('>5I',footer);assert bs==0
raw=bytearray(old[:-fs]);initOld,_,updateOld,_=u('>4I',raw,profile-base+16);wrappers=append(raw,bytes(80),16);ca=append(raw,code,16);info=append(raw,bytes(4*17+12),16)
clipAt=[];counts=[]
for name in('Floss','Hype','Riverdance','NativeDance'):
 frames=m[name];clipAt.append(append(raw,b''.join(pack('>3h',*v)for f in frames for v in f),16));counts.append(len(frames))
scripts=[append(raw,pack('>BH',14,tid)+bytes([12,18,16]),4)for tid in ids]
pack_into('>2i',raw,info,initOld-base-info,updateOld-base-info);pack_into('>4I',raw,info+8,*[x-info for x in clipAt]);pack_into('>4I',raw,info+24,*counts);pack_into('>5I',raw,info+40,*[x-info for x in scripts]);pack_into('>5H',raw,info+60,*ids)
for j,name in enumerate(('init','update')):
 origin=wrappers+j*40;delta=info-origin-16;assert -32768<=delta<32768;target=ca+symbol[name];pack_into('>10I',raw,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
pack_into('>I',raw,profile-base+12,0xec0);pack_into('>I',raw,profile-base+16,base+wrappers);pack_into('>I',raw,profile-base+24,base+wrappers+40)
raw.extend(bytes(-len(raw)%16));pack_into('>I',footer,8,len(raw)-ts-ds);raw.extend(footer);vr=place(b,slot,raw);pack_into('>4I',b.code,ent,*vr,base,base+len(raw))
place(b,41,content,grow=False,compress=False);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data)
report={'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'overlaySlot':slot,'overlayBytes':len(raw),'addedOverlayBytes':len(raw)-len(old),'instanceBytes':0xec0,'originalOverlayBytes':len(old),'wrapperOffset':wrappers,'infoOffset':info,'textIds':[f'0x{x:04X}'for x in ids],'texts':texts,'clipFrames':dict(zip(('Floss','Hype','Riverdance','NativeDance'),counts)),'productionSceneAndObjectDataUnchanged':True}
(out/'build.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps(report,indent=2,ensure_ascii=False))
