"""Prepare a loadable PAL11 NPC overlay without changing the ROM or spawning it."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,hashlib,subprocess
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/x)for x in ('layton','brundle-labor','doctor')]
from build_native import Builder,append
from build import object_text
source,bank,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);b=Builder(source.read_bytes());m=json.loads((bank/'Tenna.json').read_text())
obj=out/'actor.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'tenna/actor.c')],check=True)
code,symbol=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,bytes(32),16);info=append(data,bytes(84),16);mat=append(data,(bank/'Tenna.bin').read_bytes(),16)
pack_into('>4I',data,info,mat-info,m['display'],m['poses'],m['bones']);pack_into('>3I',data,info+28,*[m['clips'][n]['frames']for n in ('Idle','Walk','Talk')])
collider=bytearray(b.r.read(281)[0xe70:0xe9c]);pack_into('>3h',collider,32,18,95,0);data[info+40:info+84]=collider
actor=next(n for n in range(0x57,0x2b2) if b.code[0x109b20+n*32:0x109b20+(n+1)*32]==bytes(32));base=0x80e20000
while any(a<base+len(data) and z>base for a,z in [u('>2I',b.code,0x109b20+n*32+8)for n in range(0x2b2)]):base+=0x20000
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;delta=info-origin-16;target=160+symbol[name];assert -32768<=delta<32768
 pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
size=0x1e0+2*m['bones']*64;pack_into('>HBBIHHI4I',data,profile,actor,4,0,0x19,1,0,size,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16))
footer=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in (16,20,24,28)]);footer+=bytes(-(len(footer)+4)%16);data.extend(footer+pack('>I',len(footer)+4))
(out/'Tenna-Overlay.bin').write_bytes(data)
r={'sourceSHA256':hashlib.sha256(source.read_bytes()).hexdigest(),'suggestedActor':actor,'vramBase':base,'profileOffset':profile,'infoOffset':info,'meshOffset':mat,'instanceBytes':size,'overlayBytes':len(data),'bones':m['bones'],'textIds':[0,0],'colliderRadius':18,'colliderHeight':95,'placement':None,'ROMModified':False,'nativeEmulatorTested':False,'requiresActorTableAndSceneInstallation':True,'overlaySHA256':hashlib.sha256(data).hexdigest()}
(out/'Tenna-Overlay.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
