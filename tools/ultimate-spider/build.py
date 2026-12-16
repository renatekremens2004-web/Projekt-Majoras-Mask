from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,re,subprocess,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/p)for p in('layton','brundle-labor','doctor')]
from build_native import Builder,append,headers,get_command,write_scene,romio,add_dma
from reader import place
from build import object_text
from stream import prepare
src,model,music,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);b=Builder(src.read_bytes());m=json.loads((model/'mesh.json').read_text())
payload,relocate=prepare(b,music,out/'audio');slot=8;musicinfo={'sequencePhysical':b.r.entries[4][2],'sequenceBytes':0,'fontList':0x208}
# Locate the native Song-of-Time persistence mask from its original first 80 entries.
head=Path('/tmp/brundle-mm-ref/include/z64save.h').read_text();flags={n:(int(i,0),int(mask,0))for n,i,mask in re.findall(r'#define (WEEKEVENTREG_\w+)\s+PACK_WEEKEVENTREG_FLAG\((\d+), (0x[0-9A-Fa-f]+)\)',head)}
sram=Path('/tmp/brundle-mm-ref/src/code/z_sram_NES.c').read_text().split('u16 sPersistentCycleWeekEventRegs')[1].split('= {',1)[1].split('};',1)[0];sram=re.sub(r'/\*.*?\*/|//[^\n]*','',sram,flags=re.S);values=[]
for expression in sram.split(','):
 expression=expression.strip()
 if not expression:continue
 value=0
 for alt,n in re.findall(r'PERSISTENT_WEEKEVENTREG(_ALT)?\((WEEKEVENTREG_\w+)\)',expression):
  idx,mask=flags[n];value|=(2 if alt else 3)<<(2*(mask.bit_length()-1))
 values.append(value)
assert len(values)==100
pattern=pack('>80H',*values[:80]);at=b.code.find(pattern);assert at>=0 and b.code.find(pattern,at+1)==-1
oldmask=u('>H',b.code,at+198)[0];pack_into('>H',b.code,at+198,oldmask|0xff)
# Reserve the unused native collectible 31 for the one-time heart reward.
sceneFlags=[]
for line in Path('/tmp/brundle-mm-ref/include/tables/scene_table.h').read_text().splitlines():
 if not re.match(r'/\* 0x[0-9A-Fa-f]+ \*/ DEFINE_SCENE',line):continue
 match=re.search(r'PERSISTENT_CYCLE_FLAGS_SET\((.*)\)\)',line)
 sceneFlags.append(tuple(eval(x,{'__builtins__':{}},{})for x in match.group(1).split(','))if match else(0,0,0,0))
scenePattern=b''.join(pack('>4I',*v)for v in sceneFlags[3:32]);sceneMask=b.code.find(scenePattern)-3*16;assert sceneMask>=0 and b.code.find(scenePattern,sceneMask+3*16+1)==-1
oldCollectibleMask=u('>I',b.code,sceneMask+0x2d*16+12)[0];pack_into('>I',b.code,sceneMask+0x2d*16+12,oldCollectibleMask|0x80000000)
heartStart,heartEnd=u('>2I',b.code,0x11d420+0x96*8);assert heartEnd-heartStart==0x17b0
obj=out/'runtime.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-DSPIDER_PRE_VICTORY','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'ultimate-spider/runtime.c')],check=True)
code,symbol=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,bytes(32),16);info=append(data,bytes(148),16);mesh=0
pack_into('>5I',data,info,0,m['splitDisplay'],m['dlBytes'],max(m['clipFrames'])*m['bones']*24,m['bones']);pack_into('>5I',data,info+20,*m['clipStarts']);pack_into('>5I',data,info+40,*m['clipFrames']);pack_into('>3I',data,info+60,musicinfo['sequencePhysical'],musicinfo['sequenceBytes'],musicinfo['fontList'])
coll=bytearray(b.r.read(281)[0xe70:0xe9c]);pack_into('>3h',coll,32,110,120,0);pack_into('>2I',data,info+96,heartStart,heartEnd-heartStart);data[info+104:info+148]=coll
actor,base=0x56,0x80e10000;entry=0x109b20+actor*32;assert b.code[entry:entry+32]==bytes(32)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;delta=info-origin-16;assert -32768<=delta<32768;target=160+symbol[name];pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
size=0x300+128*m['bones'];pack_into('>HBBIHHI4I',data,profile,actor,5,0,0x30,1,0,size,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));footer=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);footer+=bytes(-(len(footer)+4)%16);data.extend(footer+pack('>I',len(footer)+4))
oldv=b.r.entries[8][:2];old=b.r.read(8);container=bytearray(old);musicOffset=append(container,payload,16)
modelraw=(model/'mesh.bin').read_bytes();modelOffset=append(container,(model/'dl.bin').read_bytes(),16);vertexOffset=append(container,(model/'vertices.bin').read_bytes(),16);vertex2Offset=append(container,(model/'vertices2.bin').read_bytes(),16);textureOffset=append(container,(model/'textures.bin').read_bytes(),16);poseData=bytearray()
for frame in range(sum(m['clipFrames'])):
 for bone in range(m['bones']):
  ix=u('>H',modelraw,m['rig']+(frame*m['bones']+bone)*2)[0];poseData+=modelraw[m['pool']+ix*24:m['pool']+(ix+1)*24]
poseOffset=append(container,poseData,16);offset=append(container,data,16);vr=place(b,8,container,compress=False);physical=b.r.entries[8][2];musicinfo=relocate(physical+musicOffset);b.r.data[physical+musicOffset:physical+musicOffset+len(payload)]=payload
pack_into('>I',b.r.data,physical+offset+info,vr[0]+modelOffset)
pack_into('>4I',b.r.data,physical+offset+info+72,vr[0]+vertexOffset,m['vertexBytes'],vr[0]+textureOffset,m['textureBytes'])
pack_into('>2I',b.r.data,physical+offset+info+88,vr[0]+vertex2Offset,m['vertex2Bytes'])
pack_into('>5I',b.r.data,physical+offset+info+20,*[vr[0]+poseOffset+start*m['bones']*24 for start in m['clipStarts']])
pack_into('>3I',b.r.data,physical+offset+info+60,musicinfo['sequencePhysical'],musicinfo['sequenceBytes'],musicinfo['fontList']);existing=[]
for n in range(0x2b2):
 e=0x109b20+n*32;a,z=u('>2I',b.code,e)
 if oldv[0]<=a<z<=oldv[1]:pack_into('>2I',b.code,e,a+vr[0]-oldv[0],z+vr[0]-oldv[0]);existing.append(n)
pack_into('>8I',b.code,entry,vr[0]+offset,vr[0]+offset+len(data),base,base+len(data),0,base+profile,0,0)
s=bytearray(b.r.read(1331));r=bytearray(b.r.read(1332));lists={};extra=pack('>H6hH',actor,608,170,1330,7,(30<<7)|127,127,0)
# Termina has a default and nine time/season headers; retain each original list.
from build import field_headers
for off,op,n,ptr in list(field_headers(r,3)):
 if op!=1:continue
 p=ptr&0xffffff
 if p not in lists:lists[p]=append(r,r[p:p+n*16]+extra,4)
 r[off+1]=n+1;pack_into('>I',r,off+4,0x03000000|lists[p])
rv=place(b,1332,r)
for off,op,n,ptr in list(field_headers(s,2)):
 if op==0x15:s[off+6]=255;s[off+7]=255
 if op==4:pack_into('>2I',s,ptr&0xffffff,*rv)
write_scene(b,0x2d,place(b,1331,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data)
report={'baseSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'actor':actor,'instanceBytes':size,'overlayBytes':len(data),'model':m,'music':musicinfo,'audioSlot':slot,'sharedActorsRelocated':existing,'persistenceMaskOffset':at+198,'previousPersistenceMask':oldmask,'newPersistenceMask':oldmask|255,'defeatFlag':'WEEKEVENTREG_99_08','health':48,'descentNativeFrames':18,'retreatAfterDamage':18,'retreatAfterBites':4,'heartRewardCollectible':31,'scenePersistenceMaskOffset':sceneMask+0x2d*16+12,'previousCollectibleMask':oldCollectibleMask,'heartObjectVrom':[heartStart,heartEnd],'missCounter':'WEEKEVENTREG_99_01/02/04','spawnChance':'1/12 per entry, guaranteed by eighth entry; latched until defeated','position':[608,170,1330],'existingEnemiesRemoved':'only on an active appearance, required by measured arena budget','modelStreamedOnlyWhenPresent':True};(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
