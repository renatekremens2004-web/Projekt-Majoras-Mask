"""Add the supplied OoT Starwalker guest to eleven native PAL rooms.
No scene collision, puzzles, objects, rewards or save bits are replaced.
"""
from pathlib import Path
from struct import pack,pack_into,unpack_from,iter_unpack
import sys,json,math,hashlib,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from lighting import lit_source
from object_budget import install as object_budget
sys.path[:0]=[str(HERE.parent/'layton'),str(HERE.parent/'jabu-stomach')]
from reader import place
from install import Builder,append,get_command,add_dma,write_scene,write_core_and_bank,object_text,romio,headers
ACTOR=0x42
# name, scene, room, xyz, heading in degrees, concrete complaint
PLACES=[
 ('Woodfall',0x1b,5,(1290,-1185,600),0,'Those flesh eating plants are pissing me off.'),
 ('Snowhead',0x21,4,(-620,600,-20),0,'This wizard guy is pissing me off.'),
 ('Great-Bay',0x49,12,(-250,630,-1750),0,'Those pipes are pissing me off.'),
 ('Stone-Tower',0x16,7,(1150,-20,-2220),0,'Those mirrors are pissing me off.'),
 ('Stone-Tower-Inverted',0x18,8,(0,190,-2140),0,'Defying gravity is pissing me off.'),
 ('Beneath-the-Well',0x4b,5,(-240,0,-2520),0,'Those mummies are pissing me off.'),
 ('Swamp-Spider-House',0x27,2,(270,180,-1380),0,'That giant spider that hides in this place is pissing me off'),
 ('Oceanside-Spider-House',0x28,2,(-570,180,-895),0,'those spiders are still pissing me off'),
 ('Secret-Shrine',0x60,1,(-45,0,720),0,'Those random things that look like pretzels and are hanging everywhere are pissing me off.'),
 ('Moon',0x67,0,(-550,-95,-450),0,'This surreal meadow inside the moon is pissing me off.'),
 ('Pirates-Fortress',0x14,0,(1810,-80,650),0,'Those pirates are turning me on.'),
]

def compile_c(source,obj,includes=[]):
 subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables',*sum((['-I'+str(p)]for p in includes),[]),'-o',str(obj),'-x','c',str(source)],check=True,env=__import__('os').environ|{'ZIG_GLOBAL_CACHE_DIR':'/tmp/zig-global'})
def asset(room,obj):
 elf=obj.read_bytes();shoff=unpack_from('>I',elf,32)[0];sh=[unpack_from('>10I',elf,shoff+i*40)for i in range(unpack_from('>H',elf,48)[0])];symh=next(h for h in sh if h[1]==2);st=sh[symh[6]];strings=elf[st[4]:st[4]+st[5]];syms=[]
 for at in range(symh[4],symh[4]+symh[5],16):
  n,v,size,info,other,sec=unpack_from('>IIIBBH',elf,at);syms.append((strings[n:].split(b'\0')[0].decode(),v,size,sec))
 bases={}
 for idx,h in enumerate(sh):
  if h[1]==1 and h[2]&2 and h[5]:bases[idx]=append(room,elf[h[4]:h[4]+h[5]],max(h[8],16))
 for h in sh:
  if h[1]!=9 or h[7]not in bases:continue
  for at,rel in iter_unpack('>II',elf[h[4]:h[4]+h[5]]):
   assert rel&255==2,rel;name,val,_,sec=syms[rel>>8];o=bases[h[7]]+at
   pack_into('>I',room,o,0x03000000|(bases[sec]+val+unpack_from('>I',room,o)[0]))
 _,val,size,sec=next(s for s in syms if s[0]=='gStarwalkerV51Role0DL');root=bases[sec]+val
 calls=[];bone=None;loads=0
 for a,b in iter_unpack('>II',room[root:root+size]):
  if a>>24==0xda:assert b>>24==13;bone=b;continue
  if a>>24==1:
   assert bone is not None;calls.extend([(0xda380000,bone),(a,b),(0xd8380002,64)]);loads+=1
  else:calls.append((a,b))
 display=append(room,b''.join(pack('>II',a,b)for a,b in calls),8)
 pivots=[(77,2241,13),(456,1973,13),(309,1135,13),(10,249,13),(-380,2152,13),(-666,1304,13),(-885,418,13)]
 matrices=bytearray()
 for phase in range(32):
  wave=math.sin(phase*math.tau/32)
  for bone,p in enumerate(pivots):
   a=wave*.018;c=math.cos(a);s=math.sin(a)
   R=[[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]]
   if bone==0:R=[[c,-s,0],[s,c,0],[0,0,1]]
   if bone in(1,4):
    s=s if bone==1 else -s;R=[[c,0,s],[0,1,0],[-s,0,c]]
   M=[row+[p[i]-sum(row[j]*p[j]for j in range(3))]for i,row in enumerate(R)]+[[0,0,0,1]]
   f=[round(M[r][c]*65536)for c in range(4)for r in range(4)]
   matrices.extend(pack('>16H',*[(v>>16)&65535 for v in f])+pack('>16H',*[v&65535 for v in f]))
 rig=append(room,matrices,16)
 return 0x03000000|display,rig,{'modelBytes':sum(sh[i][5]for i in bases),'matrixLoads':loads,'idleFrames':32,'rigBytes':len(matrices)}
def messages(b):
 bank,table=b.r.read(41),b.r.read(46);used={unpack_from('>H',table,a)[0]for a in range(0,len(table),8)};ids=[n for n in range(0x2fc0,0x3000)if n not in used][:len(PLACES)];assert len(ids)==len(PLACES)
 output,index=bytearray(),bytearray();header=None
 import re
 font=(HERE.parent/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
 widths=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
 def complaint(text):
  lines=['']
  for word in text.split():
   t=(lines[-1]+' '+word).lstrip()
   if sum(widths[ord(c)-32]for c in t)<=218:lines[-1]=t
   else:lines.append(word)
  assert len(lines)<=3,(text,lines)
  return b'\x11'.join(line.encode()for line in lines)

 for at in range(0,len(table)-8,8):
  tid,kind,start,end=unpack_from('>HHI4xI',table,at);old=bank[start&0xffffff:end&0xffffff]
  if tid==0x2937:header=old[:11]
  if tid==0xfffc:
   for tid2,p in zip(ids,PLACES):
    # Native two-byte delay preserves the OoT joke's pause before his name.
    raw=header+complaint(p[5])+b'\x11'+b"I'm the original      "+b'\x1f\x00\x18Starwalker\xbf'
    index.extend(pack('>HHI',tid2,0,0x07000000|len(output)));output.extend(raw.ljust((len(raw)+3)&~3,b'\0'))
  index.extend(pack('>HHI',tid,kind,0x07000000|len(output)));output.extend(old)
 index.extend(pack('>HHI',0xffff,0,0x07000000|len(output)));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
 for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
  v=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
  assert unpack_from('>I',b.code,off)[0]==opcode|v(before[which]);pack_into('>I',b.code,off,opcode|v(after[which]))
 return ids,output

def main():
 src,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
 lit,lighting=lit_source((HERE/'model.inc.c').read_text());(out/'lit-model.inc.c').write_text(lit)
 wrapper=out/'model.c';wrapper.write_text('#define F3DEX_GBI\n#define F3DEX_GBI_2\n#define _LANGUAGE_C\ntypedef unsigned long long u64;typedef unsigned int u32;typedef unsigned short u16;typedef short s16;\n#include "PR/gbi.h"\n#include "'+str(out.resolve()/'lit-model.inc.c')+'"\n')
 compile_c(wrapper,out/'model.o',[Path('/tmp/brundle-mm-ref/include')]);compile_c(HERE/'actor.c',out/'actor.o')
 b=Builder(src.read_bytes());before=hashlib.sha256(b.source).hexdigest();assert before=='027cf82cef6e5f031221890d09038f6fdbe39f4a89abef767aab217f5ce74b37'
 ids,bank=messages(b);configs=[];report=[]
 for idx,(name,ident,roomid,xyz,yaw,line)in enumerate(PLACES):
  ss,se=unpack_from('>II',b.code,0x11e980+ident*16);slot=next(i for i,e in enumerate(b.r.entries)if e[0]==ss);scene=bytearray(b.r.read(slot));_,n,rp=get_command(scene,0,4);rs,re=unpack_from('>II',scene,rp+roomid*8);rslot=next(i for i,e in enumerate(b.r.entries)if e[0]==rs);room=bytearray(b.r.read(rslot));original_size=len(room)
  display,rig,stats=asset(room,out/'model.o')
  extra=pack('>H6hH',ACTOR,*xyz,7,(yaw<<7)|127,127,idx);lists={}
  for off,op,count,ptr in list(headers(room,3)):
   if op!=1:continue
   ptr&=0xffffff
   if ptr not in lists:
    actors=room[ptr:ptr+count*16];lists[ptr]=(append(room,actors+extra,4),count+1)
   ap,ac=lists[ptr];pack_into('>BB2xI',room,off,1,ac,0x03000000|ap)
  vr=place(b,rslot,room)
  for off,op,count,ptr in headers(scene,2):
   if op!=4:continue
   for j in range(count):
    p=(ptr&0xffffff)+j*8
    if unpack_from('>2I',scene,p)==(rs,re):pack_into('>II',scene,p,*vr)
  sv=place(b,slot,scene);write_scene(b,ident,sv);stats['actorListVariants']=len(lists)
  configs.append((display,rig,ids[idx],roomid));report.append({'name':name,'scene':ident,'sceneSlot':slot,'room':roomid,'roomSlot':rslot,'position':xyz,'text':line,'textId':ids[idx],'addedRoomBytes':len(room)-original_size,**stats})
 code,symbols=object_text(out/'actor.o');textend=(160+len(code)+15)&~15;data=bytearray(textend);data[160:160+len(code)]=code;profile=append(data,bytes(32),16)
 collider=bytearray(44);collider[:6]=bytes([0,0,0,0x39,0x20,1]);collider[0x1e]=1;pack_into('>3h',collider,32,12,40,0)
 info=append(data,pack('>I',len(PLACES))+collider+bytes(len(PLACES)*16),16)
 for idx,(dl,rig,tid,room)in enumerate(configs):
  script=append(data,pack('>BH',14,tid)+bytes([12,18,16]),4);pack_into('>IIHHI',data,info+48+idx*16,dl,rig,tid,room,script-info)
 base=0x80d00000
 for idx,name in enumerate(('init','destroy','update','draw')):
  origin=idx*40;delta=info-origin-16;target=160+symbols[name]
  pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
 pack_into('>HBBIHHI4I',data,profile,ACTOR,4,0,0x39,1,0,0x1b0,*(base+i*40 for i in range(4)))
 data.extend(bytes(-len(data)%16));rel=[0x82000000|(profile-textend+i)for i in(16,20,24,28)];footer=pack('>9I',textend,len(data)-textend,0,0,4,*rel);footer+=bytes(-(len(footer)+4)%16);data.extend(footer+pack('>I',len(footer)+4))
 at=0x109b20+ACTOR*32;assert b.code[at:at+32]==bytes(32)
 newslot=1572;assert b.r.entries[newslot][2:]==(0xffffffff,0xffffffff);vr=place(b,newslot,data);pack_into('>8I',b.code,at,*vr,base,base+len(data),0,base+profile,0,0)
 budget=object_budget(b.code);write_core_and_bank(b,bank);romio.repair_checksum(b.r.data)
 with (out/'final.z64').open('wb')as f:
  for off in range(0,len(b.r.data),65536):
   chunk=b.r.data[off:off+65536]
   if any(chunk):f.write(chunk)
   else:f.seek(len(chunk),1)
  f.truncate(len(b.r.data))
 (out/'build.json').write_text(json.dumps({'baseSHA256':before,'romSHA256':hashlib.sha256(b.r.data).hexdigest(),'actor':ACTOR,'actorSlot':newslot,'overlayBytes':len(data),'lighting':lighting,'objectBudgetFix':budget,'placements':report},indent=2));print(json.dumps({'actorSlot':newslot,'overlayBytes':len(data),'placements':len(report),'out':str(out)},indent=2))
if __name__=='__main__':main()
