"""Cumulative PAL Rev1 build, preserving all earlier hacks and save layouts."""
from pathlib import Path
from struct import *
import sys,json,re,math,argparse,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'joko-klaas'))
import romio
from helpers import headers
from yaz import encode as yaz
import make_schedule,mesh
from dialogue import DIALOGUES,KEYS
romio.DMA_OFFSET=0x1a8d0
def field_headers(data,segment=3):
 """Termina Field has nine alternates, not OoT's three age/time headers."""
 assert data[0]==0x18
 table=unpack_from('>I',data,4)[0];assert table>>24==segment
 starts=[0]+[p&0xffffff for p in unpack_from('>9I',data,table&0xffffff)if p]
 assert len(starts)==10 and len(set(starts))==10
 for start in starts:
  for off in range(start,len(data)-7,8):
   cmd,n,ptr=unpack_from('>BB2xI',data,off)
   if cmd==0x14:break
   yield off,cmd,n,ptr
  else:raise AssertionError(('unterminated Field header',start))
def remove_speaker_label(raw):
 for label in [b'Joko: ',b'Klaas: ',b'Astronom: ']:
  if raw[11:].startswith(label):
   out=raw[:11]+raw[11+len(label):]
   return out.ljust((len(out)+3)&~3,b'\0')
 return raw
def object_text(path):
 elf=path.read_bytes();shoff=unpack_from('>I',elf,32)[0];sh=[unpack_from('>10I',elf,shoff+i*40)for i in range(unpack_from('>H',elf,48)[0])]
 st=sh[unpack_from('>H',elf,50)[0]];names=elf[st[4]:st[4]+st[5]]
 def secname(h):return names[h[0]:].split(b'\0')[0]
 def sec(n):
  h=next(h for h in sh if secname(h)==n);return bytearray(elf[h[4]:h[4]+h[5]])
 text=sec(b'.text');symh=next(h for h in sh if secname(h)==b'.symtab');strings=sh[symh[6]];strings=elf[strings[4]:strings[4]+strings[5]];symbols={}
 for off in range(symh[4],symh[4]+symh[5],16):
  n,val,size,info,other,section=unpack_from('>IIIBBH',elf,off);symbols[strings[n:].split(b'\0')[0].decode()]=val
 for h in sh:
  if secname(h)==b'.rel.text':
   for off,rel in iter_unpack('>II',sec(b'.rel.text')):
    w=unpack_from('>I',text,off)[0];assert rel&255==4 and w>>26==2,(path,hex(off),rel&255,hex(w));pack_into('>I',text,off,0x10000000|((w-(off//4+1))&65535))
 return text,symbols
def pack_rig(raw):
 """Affine 3x4 poses: 1.14 rotation, 1/16 model-unit translation.
 The omitted homogeneous row is always (0,0,0,1). This saves 100 KiB RAM.
 """
 out=bytearray()
 for off in range(0,len(raw),64):
  hi=unpack_from('>16h',raw,off);lo=unpack_from('>16H',raw,off+32);fixed=[(a<<16)|b for a,b in zip(hi,lo)]
  assert [fixed[k]for k in[3,7,11,15]]==[0,0,0,65536]
  for col in range(4):
   for row in range(3):
    value=round(fixed[col*4+row]/(4 if col<3 else 4096));assert -32768<=value<32768
    out+=pack('>h',value)
 assert len(out)*8==len(raw)*3
 return out
class Builder:
 def __init__(self,source):
  self.source=source;self.r=romio.Rom(source);self.code=bytearray(self.r.read(49));self.oldcore=self.r.entries[49];self.report={}
 def entry(self,slot,e):self.r.entries[slot]=e;pack_into('>4I',self.r.data,romio.DMA_OFFSET+slot*16,*e)
 def erase(self,slot):
  r=self.r;old=r.entries[slot];a=old[2];b=old[3]or a+old[1]-old[0]
  assert a not in(0,0xffffffff)
  assert all(i==slot or e[2]in(0,0xffffffff)or(e[3]or e[2]+e[1]-e[0])<=a or e[2]>=b for i,e in enumerate(r.entries)),('aliases',slot)
  r.data[a:b]=bytes(b-a)
 def place(self,slot,raw,grow=True,compress=True):
  r=self.r;raw=bytes(raw);data=yaz(raw)if compress else raw
  if compress:data=data.ljust((len(data)+15)&~15,b'\0');assert romio.decode_yaz0(data)==raw
  old=r.entries[slot];ranges=sorted((e[2],e[3]or e[2]+e[1]-e[0])for j,e in enumerate(r.entries)if e[2]not in(0,0xffffffff)and j!=slot)
  merged=[]
  for a,b in ranges:
   if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
   else:merged.append((a,b))
  at=None
  if old[2]not in(0,0xffffffff):
   oldend=old[3]or old[2]+old[1]-old[0];end=next((a for a,b in ranges if a>old[2]),len(r.data))
   if old[2]+len(data)>oldend and any(r.data[oldend:old[2]+len(data)]):end=oldend
   if old[2]+len(data)<=end:at=old[2]
  if at is None:
   for (_,left),(right,_)in zip(merged,merged[1:]+[(len(r.data),len(r.data))]):
    left=(left+15)&~15
    if right-left<len(data):continue
    window=bytearray(r.data[left:right])
    if old[2]not in(0,0xffffffff):
     a=max(left,old[2]);b=min(right,old[3]or old[2]+old[1]-old[0])
     if b>a:window[a-left:b-left]=bytes(b-a)
    match=next((m for m in re.finditer(b'\x00{16,}',window)if len(m[0])>=len(data)+16),None)
    if match:at=(left+match.start()+15)&~15;break
  assert at is not None,('no verified free space',slot,len(data))
  if at!=old[2]and old[2]not in(0,0xffffffff):self.erase(slot)
  v=(r.virtual_end+4095)&~4095 if grow else old[0]
  if grow:r.virtual_end=v+len(raw)
  self.entry(slot,(v,v+len(raw),at,at+len(data)if compress else 0));r.data[at:at+len(data)]=data
  self.report.setdefault('files',{})[slot]={'raw':len(raw),'stored':len(data),'physical':at}
  return v,v+len(raw)
 def messages(self):
  r=self.r;oldidx=r.read(46);oldbank=r.read(41);occupied={unpack_from('>H',oldidx,i)[0]for i in range(0,len(oldidx)-7,8)}
  ids=iter(i for i in range(0x2f00,0x3000)if i not in occupied);self.lines={};self.ids={}
  for key,lines in DIALOGUES.items():
   self.ids[key]=[]
   for line in lines:
    tid=next(ids);self.lines[tid]=line;self.ids[key].append(tid)
  ft=(HERE.parent/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
  ft=re.sub(r'/\*.*?\*/|//[^\n]*','',ft,flags=re.S);width=[int(float(s)*.75)for s in re.findall(r'([0-9.]+)f',ft)]
  accents=str.maketrans('ßäöüÄÖÜ','\x96\x9a\xa8\xac\x83\x91\x95')
  def body(text):
   pages=[]
   for para in text.translate(accents).split('\n'):
    lines=['']
    for word in para.split():
     candidate=' '.join(filter(None,(lines[-1],word)));assert all(32<=ord(c)<192 for c in candidate),text
     if sum(width[ord(ch)-32]for ch in candidate)<=218:lines[-1]=candidate
     else:lines.append(word)
    pages.extend(lines[j:j+4]for j in range(0,len(lines),4))
   return '\x10'.join('\x11'.join(p)for p in pages).encode('latin1')
  content=bytearray();records=bytearray();preserved={};template=None;relabeled=[]
  def add(tid,kind,b):records.extend(pack('>HHI',tid,kind,0x07000000|len(content)));content.extend(b)
  for off in range(0,len(oldidx)-8,8):
   tid,kind,ptr,nextptr=unpack_from('>HHI4xI',oldidx,off)
   if tid==0xffff:break
   old=oldbank[ptr&0xffffff:nextptr&0xffffff];preserved[tid]=old
   replacement=remove_speaker_label(old)
   if replacement!=old:relabeled.append(tid);old=replacement
   if tid==0x2937:template=old[:11]
   if tid==0xfffc:
    assert template
    for new,text in self.lines.items():
     b=template+body(text)+b'\x19\xbf';add(new,0,b.ljust((len(b)+3)&~3,b'\0'))
   add(tid,kind,old)
  records.extend(pack('>HHI',0xffff,0,0x07000000|len(content)));self.pendingBank=bytes(content)
  # Reserve the old code allocation for the new streamed text + lossless code.
  old=r.entries[41];self.erase(41);self.entry(41,(old[0],old[0]+len(content),self.oldcore[2],0))
  startbefore,endbefore=r.entries[46][:2];startafter,endafter=self.place(46,records,True,False)
  ref=0xb2c9c
  for off,val,before,opcode in[(ref-40,startafter,startbefore,0x3c070000),(ref+4,startafter,startbefore,0x24e70000),(ref-4,endafter,endbefore,0x3c0e0000),(ref,endafter,endbefore,0x25ce0000)]:
   expected=((before+0x8000)>>16)&65535 if opcode>>26==15 else before&65535;assert unpack_from('>I',self.code,off)[0]==opcode|expected
   pack_into('>I',self.code,off,opcode|((((val+0x8000)>>16)&65535)if opcode>>26==15 else val&65535))
  self.report['messages']={'new':len(self.lines),'oldPreserved':len(preserved)-len(relabeled),'speakerLabelsRemoved':relabeled,'bankBytes':len(content),'ids':self.ids}
 def overlay(self,actor,slot,base,source,modeldata=None):
  text,symbols=object_text(HERE/(source+'.o'));textend=(160+len(text)+15)&~15;data=bytearray(textend);data[160:160+len(text)]=text
  def add(raw):data.extend(bytes(-len(data)%16));o=len(data);data.extend(raw);return o
  profile=add(bytes(32));info=add(bytes(172))
  if actor==0x2c:
   phase=add(self.schedule);pack_into('>Ii',data,info,len(self.phases),phase-info)
  if actor==0x2c:
   for idx,key in enumerate(KEYS):
    script=bytearray()
    for tid in self.ids[key]:script+=pack('>BH',14,tid)+bytes([12])
    script+=bytes([18,16]);ptr=add(script);pack_into('>I',data,info+24+idx*4,ptr-info);pack_into('>H',data,info+92+idx*2,self.ids[key][0])
   collider=bytearray(self.r.read(281)[0xe70:0xe9c]);pack_into('>hh',collider,32,18,68);data[info+128:info+172]=collider
  if modeldata:
   model,dl,report=modeldata;rig=(len(model)+15)&~15
   if actor==0x2c:model.extend(bytes(rig-len(model)));model.extend(pack_rig((self.assets/'doctor-rig.bin').read_bytes()))
   mat=add(model);pack_into('>iII',data,info+12,mat-info,dl,rig);self.report[source]=report|{'rigBytes':61440 if actor==0x2c else 0}
  for idx,name in enumerate(['init','destroy','update','draw']):
   off=idx*40;delta=info-(off+16);target=160+symbols[name]
   words=[0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(delta&65535),0x04110000|((target-(off+24))//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020]
   for k,w in enumerate(words):pack_into('>I',data,off+k*4,w)
  pack_into('>i',data,info+8,120-info)
  pack_into('>HBBIHHI4I',data,profile,actor,4 if actor==0x2c else 1,0,0x18 if actor==0x2c else 0x10,1,0,0xc20 if actor==0x2c else 0x144,*(base+i*40 for i in range(4)))
  data.extend(bytes(-len(data)%16));rel=[0x82000000|(profile-textend+j)for j in[16,20,24,28]];footer=pack('>9I',textend,len(data)-textend,0,0,4,*rel);footer+=bytes(-(len(footer)+4)%16);footer+=pack('>I',len(footer)+4);data.extend(footer)
  vr=self.place(slot,data);entry=0x109b20+actor*32;assert self.code[entry:entry+32]==bytes(32)
  pack_into('>8I',self.code,entry,*vr,base,base+len(data),0,base+profile,0,0)
  self.report[source]|={'overlayBytes':len(data),'profile':profile,'info':info,'symbols':symbols,'base':base}
 def player(self):
  old=bytearray(self.r.read(56));footerOffset=unpack_from('>I',old,len(old)-4)[0];ft=bytes(old[-footerOffset:]);ts,ds,rs,bs,nr=unpack_from('>5I',ft);end=ts+ds+rs;assert end==len(old)-footerOffset and bs==0
  text,symbols=object_text(HERE/'director.o');extra=bytearray(192+len(text));extra[192:]=text
  extra.extend(bytes(-len(extra)%16));info=len(extra);extra.extend(bytes(172));extra.extend(bytes(-len(extra)%16));phase=len(extra);extra.extend(self.schedule)
  pack_into('>Ii',extra,info,len(self.phases),phase-info)
  # BAL supplies an actual RAM-relative anchor, including overlay relocation.
  target=192+symbols['director'];oldtarget=0x8085e4d0;newbase=0x8082d140+end
  for off,previous,initial in[(0,oldtarget,0),(96,0x808411b8,1)]:
   delta=(previous-(newbase+off+24))&0xffffffff
   words=[0x27bdffd8,0xafbf0024,0xafa40020,0xafa5001c,0x04110001,0,
    0x3c190000|(delta>>16),0x37390000|(delta&65535),0x033fc821,0x0320f809,0,
    0x8fa40020,0x8fa5001c,0x04110001,0,0x27e60000|((info-off-60)&65535),
    0x04110000|((target-off-68)//4&65535),0x24070000|initial,0x8fbf0024,0x03e00008,0x27bd0028]
   for k,w in enumerate(words):pack_into('>I',extra,off+k*4,w)
  extra.extend(bytes(-len(extra)%16));ft=bytearray(ft);pack_into('>I',ft,8,rs+len(extra));data=old[:end]+extra+ft
  vr=self.place(56,data,True,True);base=0x8082d140
  entry=0x12348c;assert unpack_from('>I',self.code,entry+12)[0]==base
  pack_into('>4I',self.code,entry+4,*vr,base,base+len(data))
  assert unpack_from('>I',self.code,0xbbc58)[0]==0x2484e4d0 # Player_Update original signed pair.
  pack_into('>I',self.code,0xbbc4c,0x3c040000|(((newbase+0x8000)>>16)&65535));pack_into('>I',self.code,0xbbc58,0x24840000|(newbase&65535))
  assert unpack_from('>I',self.code,0xbbc30)[0]==0x248411b8
  init=newbase+96;pack_into('>I',self.code,0xbbc28,0x3c040000|(((init+0x8000)>>16)&65535));pack_into('>I',self.code,0xbbc30,0x24840000|(init&65535))
  self.report['director']={'wrapperVRAM':newbase,'extraBytes':len(extra),'chainsOriginalUpdate':oldtarget,'initializedBefore':end,'infoOffset':end+info,'cOffset':end+192,'symbols':symbols}
 def tardis_world(self):
  r=self.r;sc=bytearray(r.read(1331));rd=bytearray(r.read(1332))
  extra=pack('>H6hH',0x2e,3720,254,1630,7,(248<<7)|127,127,0)
  fieldCommands=list(field_headers(rd))
  for off,op,n,ptr in fieldCommands:
   if op!=1:continue
   arr=rd[ptr&0xffffff:(ptr&0xffffff)+n*16];rd.extend(bytes(-len(rd)%16));offset=len(rd);rd.extend(arr+extra);pack_into('>BB2xI',rd,off,1,n+1,0x03000000|offset)
  old=pack('>2I',*r.entries[1332][:2]);new=pack('>2I',*self.place(1332,rd));sc=bytearray(sc.replace(old,new))
  self.report['tardisRoomHeaders']=sum(op==1 for _,op,_,_ in fieldCommands)
  ptr=next(p&0xffffff for _,op,n,p in headers(sc,2)if op==3)
  nv,vp,np,pp=unpack_from('>H2xIH2xI',sc,ptr+12);verts=bytearray(sc[vp&0xffffff:(vp&0xffffff)+nv*6]);polys=bytearray(sc[pp&0xffffff:(pp&0xffffff)+np*16])
  surf=unpack_from('>I',sc,ptr+28)[0]&0xffffff;types=max(unpack_from('>H',polys,o)[0]for o in range(0,len(polys),16))+1
  surfaces=sc[surf:surf+types*8]+bytes(8);theta=math.radians(248);points=[]
  for y in[254,364]:
   for x,z in[(-27.5,-27.5),(27.5,-27.5),(27.5,27.5),(-27.5,27.5)]:points.append((round(3720+x*math.cos(theta)+z*math.sin(theta)),y,round(1630-x*math.sin(theta)+z*math.cos(theta))))
  verts+=b''.join(pack('>3h',*v)for v in points)
  faces=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
  for a,c,b in faces:
   A,B,C=[points[k]for k in[a,b,c]];u=[B[j]-A[j]for j in range(3)];v=[C[j]-A[j]for j in range(3)];n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];length=math.sqrt(sum(t*t for t in n));n=[t/length for t in n];dist=-round(sum(n[j]*A[j]for j in range(3)));normal=[max(-32767,min(32767,round(t*32767)))for t in n]
   polys+=pack('>4H4h',types,nv+a,nv+b,nv+c,*normal,dist)
  def add(raw):sc.extend(bytes(-len(sc)%16));o=len(sc);sc.extend(raw);return 0x02000000|o
  vv=add(verts);ppp=add(polys);ss=add(surfaces);pack_into('>H2xIH2xII',sc,ptr+12,nv+8,vv,np+12,ppp,ss)
  vr=self.place(1331,sc,True)
  pack_into('>2I',self.code,0x11e980+0x2d*16,*vr)
  self.report['tardisCollision']={'center':[3720,254,1630],'height':110,'width':55,'addedVertices':8,'addedPolygons':12}
 def joko_facing(self):
  # Keep the existing overlay/assets and redirect only its player-yaw load.
  # The original next instruction is independent and remains the JAL delay slot.
  slot=1568;data=bytearray(self.r.read(slot));oldSize=len(data);tail=unpack_from('>I',data,len(data)-4)[0]
  footer=bytes(data[-tail:]);ts,ds,rs,bs,count=unpack_from('>5I',footer)
  assert ts+ds+rs==len(data)-tail and bs==0
  site=0x994;assert unpack_from('>2I',data,site)==(0x94810092,0x948700be)
  del data[-tail:];at=len(data);base=0x80e00000
  # AT is the original destination. No live register except RA is clobbered;
  # update already saves/restores RA. In region 12 use the current body yaw,
  # making its existing turn delta zero. Other regions read player yaw as before.
  words=[0x9481001c,0x00010842,0x3821000c,0x14200003,0,
         0x03e00008,0x948100be,0x03e00008,0x94810092]
  data.extend(pack('>9I',*words));data.extend(bytes(-len(data)%16))
  pack_into('>I',data,site,0x0c000000|(((base+at)>>2)&0x3ffffff))
  rel=list(unpack_from('>'+str(count)+'I',footer,20))+[0x44000000|site]
  ft=pack('>5I',ts,ds+len(data)-at,rs,bs,len(rel))+pack('>'+str(len(rel))+'I',*rel)
  ft+=bytes(-(len(ft)+4)%16);ft+=pack('>I',len(ft)+4);data.extend(ft)
  vr=self.place(slot,data,True,True);entry=0x109b20+0x2b*32
  pack_into('>2I',self.code,entry,*vr);pack_into('>I',self.code,entry+12,base+len(data))
  self.report['jokoFacing']={'site':site,'trampoline':at,'newRelocation':0x44000000|site,'bytesAdded':len(data)-oldSize}
 def finish(self,out):
  packed=yaz(bytes(self.code));packed=packed.ljust((len(packed)+15)&~15,b'\0');assert romio.decode_yaz0(packed)==self.code
  bank=self.pendingBank.ljust((len(self.pendingBank)+15)&~15,b'\0');available=self.oldcore[1]-self.oldcore[0];assert len(bank)+len(packed)<=available,('core/text repack',len(bank),len(packed),available)
  at=self.oldcore[2];self.r.data[at:at+available]=bytes(available);self.r.data[at:at+len(bank)]=bank;self.r.data[at+len(bank):at+len(bank)+len(packed)]=packed
  self.entry(49,(*self.oldcore[:2],at+len(bank),at+len(bank)+len(packed)))
  romio.repair_checksum(self.r.data);assert len(self.r.data)==len(self.source)==67108864
  (out/'test.z64').write_bytes(self.r.data);self.report['romSHA256']=hashlib.sha256(self.r.data).hexdigest();self.report['corePacking']={'textBytes':len(bank),'codeBytes':len(packed),'remaining':available-len(bank)-len(packed)}
  (out/'metadata.json').write_text(json.dumps(self.report,indent=2));(out/'dialoge.txt').write_text('\n\n'.join(f'{tid:04X} {text}'for tid,text in self.lines.items()))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('assets',type=Path);p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(exist_ok=True,parents=True)
 b=Builder(a.baseline.read_bytes());b.assets=a.assets;b.schedule,b.phases=make_schedule.build(b.r)
 b.messages();b.joko_facing();b.player();b.overlay(0x2c,1569,0x80e00000,'actor',mesh.doctor(a.assets));b.overlay(0x2e,1570,0x80e00000,'tardis',mesh.tardis(a.assets));b.tardis_world();b.finish(a.output);print(json.dumps(b.report,indent=2))
