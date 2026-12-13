"""Cumulative PAL11 Patrick encounters; the original save and quest state remain intact."""
from pathlib import Path
from collections import defaultdict
from struct import pack,pack_into,unpack_from as u
import sys,json,re,subprocess,hashlib,math,zipfile
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'doctor'),str(T/'layton'),str(T/'brundle-labor'),str(T/'pikmin')]
from build_native import Builder,append,headers,get_command,write_scene,romio
from build import object_text
from reader import place
from build_quest import write_core_and_bank
from quest_dialogue import encode
import mesh
d={};exec(Path(__file__).with_name('dialogue.py').read_text(),d);TEXTS=d['TEXTS']
import importlib.util
spec=importlib.util.spec_from_file_location('patrick_music',Path(__file__).with_name('music.py'));music=importlib.util.module_from_spec(spec);spec.loader.exec_module(music)

def messages(b):
 bank,table=b.r.read(41),b.r.read(46);raw={}
 for at in range(0,len(table)-8,8):
  tid,kind,s,end=u('>HHI4xI',table,at)
  if tid==0xffff:break
  raw[tid]=(kind,bytes(bank[s&0xffffff:end&0xffffff]))
 ids=[n for n in range(0x2f00,0x3000)if n not in raw][:len(TEXTS)];assert len(ids)==len(TEXTS)
 font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];width=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
 def wrap(text):
  pages=[];lines=[]
  for sentence in re.split(r'(?<=[.!?]) +',text):
   rows=[b'']
   for word in encode(sentence).split():
    cand=rows[-1]+(b' 'if rows[-1]else b'')+word
    if sum(width[c-32]for c in cand)<=218:rows[-1]=cand
    else:rows.append(word)
   if len(lines)+len(rows)>4 and lines:pages.append(b'\x11'.join(lines));lines=[]
   while len(rows)>4:pages.append(b'\x11'.join(rows[:4]));rows=rows[4:]
   lines+=rows
  if lines:pages.append(b'\x11'.join(lines))
  return b'\x10'.join(pages)
 add={tid:(0,raw[0x2937][1][:11]+wrap(text)+b'\x19\xbf')for tid,text in zip(ids,TEXTS)}
 # Deliberate clause boundaries; never leave an isolated "Ja." page or
 # split a question at the final wrapped word.
 ghostPages=json.loads(Path(__file__).with_name('ghost-dialogue-pages.json').read_text())
 assert ' '.join(ghostPages)==TEXTS[9]
 def flow(page):
  rows=[b'']
  for word in encode(page).split():
   cand=rows[-1]+(b' ' if rows[-1] else b'')+word
   if sum(width[c-32] for c in cand)<=218:rows[-1]=cand
   else:rows.append(word)
  return b'\x11'.join(rows)
 encoded=[flow(page) for page in ghostPages]
 assert all(b'\x10' not in page and page.count(b'\x11')<4 for page in encoded)
 add[ids[9]]=(0,raw[0x2937][1][:11]+b'\x10'.join(encoded)+b'\x19\xbf')
 for tid,text in json.loads(Path(__file__).with_name('swamp_dialogue.json').read_text()).items():
  tid=int(tid,16);add[tid]=(raw[tid][0],raw[tid][1][:11]+wrap(text)+bytes([0xe0 if tid==0xbfe else 0x19,0xbf]))
 add[ids[10]]=(0,raw[0x2937][1][:11]+wrap(TEXTS[10])+b'\x11\x11\x02\xc2Ja\x11Nein\xbf')
 # Keep the spirit owl's face clear: PAL message-header position 3 is bottom.
 for tid in (ids[9],ids[10]):
  kind,body=add[tid];add[tid]=(kind,body[:1]+bytes([(body[1]&15)|0x30])+body[2:])
 add[0x2c]=(0,raw[0x26][1][:2]+b'\xfe'+raw[0x26][1][3:11]+wrap('Du hast den Krabbenburger erhalten. Moment mal.')+b'\xbf')
 content=bytearray();index=bytearray();ordered=[]
 for tid,val in raw.items():
  if tid==0xfffc:ordered+=list((k,v)for k,v in add.items()if k not in raw)
  ordered.append((tid,add.get(tid,val)))
 for tid,(kind,msg)in ordered:
  assert len(msg)<1280,(tid,len(msg));index+=pack('>HHI',tid,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
 index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
 for off,op,w in((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
  val=lambda n:(((n+0x8000)>>16)if op>>26==15 else n)&65535
  assert u('>I',b.code,off)[0]==op|val(before[w]);pack_into('>I',b.code,off,op|val(after[w]))
 return ids,content

def static(root,name):
 m=json.loads((root/(name+'.json')).read_text());groups=defaultdict(list)
 scale=.4 if name=='Burger'else 1.3
 for part in m['parts']:groups[(name,str(root/part['texture']))]+=[[(*v[:2],*[q*scale for q in v[2:5]],*v[5:])for v in tri]for tri in part['triangles']]
 return mesh.convert(groups,False,texture_sizes={name:(32,32)} if name=='Burger'else None)

def relocate_blob(raw,offset,segment=11):
 out=bytearray(raw)
 for at in range(0,len(out)-7,8):
  a,z=u('>2I',out,at)
  if a>>24 in(0x01,0xde,0xfd,0xda)and z>>24==11 and(z&0xffffff)<len(raw):pack_into('>I',out,at+4,segment<<24|(offset+(z&0xffffff)))
 return out

def main():
 src,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True,parents=True);assets=Path(sys.argv[3])if len(sys.argv)>3 else out/'inputs';
 if len(sys.argv)<=3:
  with zipfile.ZipFile(T.parent/'media/Patrick/Build-Inputs.zip')as z:z.extractall(assets)
 b=Builder(src.read_bytes());assert hashlib.sha256(b.source).hexdigest()=='4feb798d81f56f07526fa80dfb043d632392725af20e0fbea26974eae2af1960'

 sys.path.insert(0,str(T/'player-lighting'));from repair import repair
 lighting={}
 for obj,sk in[(0x14d,0x12c34),(0x154,0xba24)]:
  vr=u('>2I',b.code,0x11d420+obj*8);slot=next(j for j,e in enumerate(b.r.entries)if e[:2]==vr);fixed,report=repair(b.r.read(slot),sk);place(b,slot,fixed,grow=False);lighting[hex(obj)]=report
 # Preserve the three new owl encounters and post-song dialogue across Song of Time.
 persistence=u('>H',b.code,0x121bb0+98*2)[0];pack_into('>H',b.code,0x121bb0+98*2,persistence|0x0ff0)
 assert b.code[0x132cd0+0x20a:0x132cd0+0x20d]==bytes(3)
 b.code[0x132cd0+0x20a:0x132cd0+0x20d]=bytes([2,16,30])
 ids,bank=messages(b);rig=assets/'rig';m=json.loads((rig/'rigged.json').read_text());groups=defaultdict(list)
 for part in sorted(m['parts'],key=lambda p:p['texture']=='Face01.png'):
  tris=part['triangles']
  if part['texture']=='Face01.png':tris=[[(*v[:2],*[v[2+j]+v[5+j]*3 for j in range(3)],*v[5:])for v in tri]for tri in tris]
  wrapped=[]
  for tri in tris:
   for ux in range(math.floor(min(v[0]for v in tri)),math.floor(max(v[0]for v in tri))+1):
    for vy in range(math.floor(min(v[1]for v in tri)),math.floor(max(v[1]for v in tri))+1):
     poly=mesh.clip(mesh.clip(mesh.clip(mesh.clip(tri,0,ux,True),0,ux+1,False),1,vy,True),1,vy+1,False)
     poly=[(v[0]-ux,v[1]-vy,*v[2:])for v in poly]
     for k in range(1,len(poly)-1):wrapped.append((poly[0],poly[k],poly[k+1]))
  groups[(part['texture'],str(rig/part['texture']))]+=wrapped
 sizes={p['texture']:(32,32)if p['texture']=='Skin01.png'else(64,64)for p in m['parts']}
 raw,display,stats=mesh.convert(groups,True,shared_joints=True,bone_count=6,texture_sizes=sizes);poses=bytearray()
 for mode in('Idle','Walk','Talk','Flail','Leap'):
  assert len(m['animations'][mode])==64
  for frame in m['animations'][mode]:
   for matrix in frame:
    for col in range(4):
     for row in range(3):poses+=pack('>h',round(matrix[row][col]*(16384 if col<3 else 16)))
 pose=append(raw,poses,16);banana,bananaDL,bstats=static(assets/'props','Banana');ba=append(raw,b'',16);raw+=relocate_blob(banana,ba);bananaDL+=ba
 obj=out/'actor.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(Path(__file__).with_name('actor.c'))],check=True)
 code,symbol=object_text(obj);ts=(240+len(code)+15)&~15;data=bytearray(ts);data[240:240+len(code)]=code;profile=append(data,bytes(32),16);info=append(data,bytes(192),16)
 scripts=[]
 for j,tid in enumerate(ids):
  s=pack('>BH',14,ids[3]if j==4 else tid)+bytes([12,18])
  if j==3:s+=pack('>BHHBH',6,0x26,0,0x2f,0)+bytes([0x2e,18])+pack('>BH',14,ids[4])+bytes([12,18])
  if j==4:s+=pack('>BH',14,ids[4])+bytes([12,18])
  s+=bytes([16]);scripts.append(append(data,s,4))
 # Private ghost model preserves every other native owl instance.
 from ghost_assets import model
 ghost=model(b);gm=append(data,ghost,16);gs=append(data,(Path(__file__).parent/'ghost-owl.aseq').read_bytes(),16)
 pack_into('>6I',data,info+160,ids[9],gm-info,0,len((Path(__file__).parent/'ghost-owl.aseq').read_bytes()),0x20a,ids[10])
 pack_into('>I',data,info+184,ids[11])
 mat=append(data,raw,16);pack_into('>4I',data,info,mat-info,display,pose,6);pack_into('>9I',data,info+16,*[s-info for s in scripts[:9]]);pack_into('>9I',data,info+52,*ids[:9]);pack_into('>I',data,info+88,bananaDL);pack_into('>I',data,info+104,(160-info)&0xffffffff)
 collider=bytearray(b.r.read(281)[0xe70:0xe9c]);pack_into('>3h',collider,32,28,75,0);data[info+108:info+152]=collider
 base=0x80da0000;actor=0x52;entry=0x109b20+actor*32;assert b.code[entry:entry+32]==bytes(32)
 for j,name in enumerate(('init','destroy','update','draw','freeze','ghostdraw')):
  origin=j*40;delta=info-origin-16;assert -32768<=delta<32768;target=240+symbol[name];pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(delta&65535),0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
 pack_into('>HBBIHHI4I',data,profile,actor,4,0,0x100019,1,0,0xb00,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data+=ft+pack('>I',len(ft)+4)
 # Promoting the reserved model to a native get-item object leaves the original
 # archive and every other get-item untouched.
 burger,bdl,bgstats=static(assets/'props','Burger')
 # Player owns an 8 KiB get-item buffer. Keep the supplied burger below that
 # fixed limit; do not enlarge its global allocation or copy the old nut bank.
 hole=0xe90;getobj=bytearray(burger[:hole])+bytes(16)+burger[hole:]
 if len(burger)<hole:getobj=bytearray(burger)+bytes(hole-len(burger)+16)
 for at in range(0,len(burger)-7,8):
  a,z=u('>2I',burger,at)
  if a>>24 in(0x01,0xde,0xfd,0xda)and z>>24==11 and(z&0xffffff)<len(burger):
   old=z&0xffffff;pack_into('>I',getobj,at+(16 if at>=hole else 0)+4,0x06000000|old+(16 if old>=hole else 0))
 pack_into('>4I',getobj,hole,0xde000000,0x06000000|bdl+(16 if bdl>=hole else 0),0xdf000000,0)
 assert len(getobj)<=0x2000,('native get-item buffer',len(getobj))

 old=bytes(b.r.read(8));oldvr=b.r.entries[8][:2];container=bytearray(old);ao=append(container,data,16);oo=append(container,getobj,16);mus,fixmusic=music.prepare(b,assets/'music/Loop.wav',out/'stream',assets/'sfx/Patrick.wav');mo=append(container,mus,16);vr=place(b,8,container,compress=False);physical=b.r.entries[8][2];musicinfo=fixmusic(physical+mo);pack_into('>I',container,ao+info+168,physical+ao+gs);container[mo:mo+len(mus)]=mus;pack_into('>3I',container,ao+info+92,musicinfo['sequenceOffset'],musicinfo['sequenceBytes'],musicinfo['privateFontList']);pack_into('>2I',container,ao+info+152,musicinfo['crySequenceOffset'],musicinfo['crySequenceBytes']);place(b,8,container,grow=False,compress=False)
 delta=vr[0]-oldvr[0]
 for j in range(0x2b2):
  at=0x109b20+j*32;x,y=u('>2I',b.code,at)
  if oldvr[0]<=x<y<=oldvr[1]:pack_into('>2I',b.code,at,x+delta,y+delta)
 for j in range(0x283):
  at=0x11d420+j*8;x,y=u('>2I',b.code,at)
  if oldvr[0]<=x<y<=oldvr[1]:pack_into('>2I',b.code,at,x+delta,y+delta)
 pack_into('>8I',b.code,entry,vr[0]+ao,vr[0]+ao+len(data),base,base+len(data),0,base+profile,0,0)
 assert b.code[0x11d420+0x1e*8:0x11d420+0x1e*8+8]==bytes(8);pack_into('>2I',b.code,0x11d420+0x1e*8,vr[0]+oo,vr[0]+oo+len(getobj))
 player=bytearray(b.r.read(56));table=190884;assert player[table+37*6:table+37*6+6]==bytes.fromhex('03a049260121');idx=table+43*6;gid=abs(u('>b',player,idx+2)[0]);pack_into('>BBbBH',player,idx,0x31,0xa0,gid,0x2c,0x1e);place(b,56,player,grow=False)
 placements=[]
 # Original coast umbrella apex (-49,250,3804); the talons sit on its sloping canopy.
 specs=[(0x49,8,(550,165,1280),0),(0x49,0,(-80,225,640),1),(0x49,7,(-2020,-570,-2050),2),(0x5f,0,(135,2640,220),3),(0x38,0,(0,0,0),4),(0x37,0,(-49,244,3804),5),(0x49,5,(1080,-690,-2280),6),(0x49,0,(-80,225,585),7),(0x13,0,(-852,256,2598),8),(0x45,1,(-362,376,2836),9)]
 for sid in dict.fromkeys(q[0]for q in specs):
  v=u('>2I',b.code,0x11e980+sid*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss));_,_,rp=get_command(s,0,4)
  for room in dict.fromkeys(q[1]for q in specs if q[0]==sid):
   rv=u('>2I',s,rp+room*8);rs=next(i for i,e in enumerate(b.r.entries)if e[:2]==rv);r=bytearray(b.r.read(rs));selected=[q for q in specs if q[:2]==(sid,room)];extra=b''.join(pack('>H6hH',actor,*pos,7,127,127,role)for _,_,pos,role in selected);lists={};olist={}
   for at,op,n,ptr in list(headers(r,3)):
    p=ptr&0xffffff
    if op==1:
     if p not in lists:
      entries=bytearray(r[p:p+n*16])
      if sid==0x49 and room==0:
       rows=[entries[q*16:(q+1)*16]for q in range(n)]
       rows=[row for row in rows if not(u('>H',row,0)[0]&2047==0x22d and u('>3h',row,2)==(-605,105,0))]
       assert len(rows)==n-1
       entries=bytearray(b''.join(rows))
      if sid==0x49 and room==7:
       found=0
       for q in range(n):
        if u('>H',entries,q*16)[0]&2047==6 and u('>H',entries,q*16+14)[0]==0x14db:pack_into('>H',entries,q*16+14,0x1580|27);found+=1
       assert found==1
      lists[p]=append(r,entries+extra,4)
     r[at+1]=n+len(selected)-(1 if sid==0x49 and room==0 else 0);pack_into('>I',r,at+4,0x03000000|lists[p])
    if op==0xb and any(role in(5,6,9)for _,_,_,role in selected):
     vals=list(u('>'+str(n)+'H',r,p))
     if 0xfd not in vals:
      if p not in olist:olist[p]=append(r,pack('>'+str(n+1)+'H',*vals,0xfd),4)
      r[at+1]=n+1;pack_into('>I',r,at+4,0x03000000|olist[p])
   pack_into('>2I',s,rp+room*8,*place(b,rs,r));placements+=selected
  write_scene(b,sid,place(b,ss,s))
 place(b,41,bank,grow=False,compress=False);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data)
 report={'lighting':lighting,'animationFrames':64,'animationBlendTicks':6,'base':hashlib.sha256(b.source).hexdigest(),'target':hashlib.sha256(b.r.data).hexdigest(),'actor':actor,'instanceBytes':0xb00,'overlayBytes':len(data),'containerBytes':len(container),'profile':profile,'info':info,'placements':placements,'music':musicinfo,'textIds':ids,'mesh':stats,'banana':bstats,'burger':bgstats,'getItemId':44,'originalArchiveRetained':True}
 (out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
