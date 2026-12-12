"""Incremental Layton dialogue/hat revision on the cumulative current ROM."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,re,subprocess
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'brundle-labor'),str(T/'doctor'),str(T/'layton')]
from build_native import Builder,append,romio
from build import object_text
from reader import place
from quest_dialogue import encode
from build_quest import write_core_and_bank
src,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes())
font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
width=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
def wrap(text):
 lines=[b'']
 for w in encode(text).split():
  line=lines[-1]+(b' 'if lines[-1]else b'')+w
  if sum(width[c-32]for c in line)<=218:lines[-1]=line
  else:lines.append(w)
 return lines
lines=json.loads((T/'layton/dialogue.json').read_text());bank=b.r.read(41);table=b.r.read(46);raw={}
for at in range(0,len(table)-8,8):
 tid,kind,start,end=u('>HHI4xI',table,at)
 if tid==65535:break
 raw[tid]=(kind,bytes(bank[start&0xffffff:end&0xffffff]))
ids=dict(zip(lines,[i for i in range(0x2f00,0x3000)if i not in raw]))
new={}
for key,text in lines.items():
 pages=[];page=''
 sentences=[]
 for sentence in re.split(r'(?<=[.!?]) +',text):sentences.extend(re.split(r'(?<=,) +',sentence) if len(wrap(sentence))>4 else [sentence])
 for sentence in sentences:
  candidate=(page+' '+sentence).strip()
  if len(wrap(candidate))>4:
   if page:pages.append(b'\x11'.join(wrap(page)))
   assert len(wrap(sentence))<=4;page=sentence
  else:page=candidate
 if page:pages.append(b'\x11'.join(wrap(page)))
 new[ids[key]]=(0,raw[0x2937][1][:11]+b'\x10'.join(pages)+b'\x19\xbf')
content=bytearray();index=bytearray()
for tid,value in list(raw.items())+list(new.items()):
 if tid==0xfffc:continue
 kind,msg=value;index+=pack('>HHI',tid,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
# Preserve original record order, placing additions before the final sentinel.
kind,msg=raw[0xfffc];index+=pack('>HHI',0xfffc,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0');index+=pack('>HHI',65535,0,0x07000000|len(content))
old=b.r.entries[46][:2];newvr=place(b,46,index,compress=False)
for off,op,k in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 v=lambda x:(((x+0x8000)>>16)if op>>26==15 else x)&65535
 assert u('>I',b.code,off)[0]==op|v(old[k]);pack_into('>I',b.code,off,op|v(newvr[k]))
subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(out/'actor.o'),'-x','c',str(T/'layton/actor.c')],check=True)
ent=0x109b20+0x37*32;vstart,vend,base,_,_,prof,_,_=u('>8I',b.code,ent);slot=next(i for i,e in enumerate(b.r.entries)if e[:2]==(vstart,vend));old=b.r.read(slot);foot=len(old)-u('>I',old,len(old)-4)[0];info0=16+u('>h',old,18)[0]
code,symbol=object_text(out/'actor.o');ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,old[prof-base:prof-base+32],16);info=append(data,bytes(176),16)
blocks=sorted({foot,*[info0+j*88+u('>I',old,info0+j*88)[0]for j in range(2)],*[info0+j*88+d for j in range(2)for d in u('>3I',old,info0+j*88+68)if d]})
for j in range(2):
 at=info+j*88;oa=info0+j*88;data[at:at+68]=old[oa:oa+68];anchor=oa+u('>I',old,oa)[0];end=next(x for x in blocks if x>anchor);where=append(data,old[anchor:end],16);pack_into('>I',data,at,where-at)
 if j: data[at+84:at+88]=old[oa+80:oa+84]
 else:
  for n,key in enumerate(('intro','reward','thanks','repeat')):
   script=pack('>BH',14,ids[key])+b'\x0c\x12'
   if n==1:script+=pack('>BHH',6,0x8a,0)+pack('>BH',0x2f,0)+b'\x2e\x12'+pack('>BH',0x11,0x2240)
   start=append(data,script+b'\x10');pack_into('>I',data,at+68+n*4,start-at)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;delta=(160+symbol[name]-origin-24)//4;pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|((info-origin-16)&65535),0x04110000|(delta&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
pack_into('>4I',data,profile+16,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+pack('>I',len(ft)+4));vr=place(b,slot,data);pack_into('>8I',b.code,ent,*vr,base,base+len(data),0,base+profile,0,0)
write_core_and_bank(b,content);romio.repair_checksum(b.r.data);(out/'test.z64').write_bytes(b.r.data);(out/'build.json').write_text(json.dumps({'messages':ids,'actorSlot':slot,'introFlag':'WEEKEVENTREG_99_10','source':str(src)},indent=2))
