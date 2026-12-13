"""Keep the farm, race and carriage logic; distinguish the native bandit flag."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,subprocess,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor'),str(T/'doctor')]
from build_native import Builder,append,romio
from reader import place
from build import object_text
src,model,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());m=json.loads((model/'mesh.json').read_text());obj=out/'farmers.o'
subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'farmers-lottery/farmers.c')],check=True)
code,symbol=object_text(obj);ent=0x109b20+0x67*32;v=u('>8I',b.code,ent);slot=next(i for i,e in enumerate(b.r.entries)if e[:2]==v[:2]);old=b.r.read(slot);foot=len(old)-u('>I',old,len(old)-4)[0];ts,ds,rs,bs,nr=u('>5I',old,foot);records=list(u('>'+str(nr)+'I',old,foot+20));profile=v[5]-v[2];orig=u('>4I',old,profile+16);raw=bytearray(old[:foot]);raw.extend(bytes(v[3]-v[2]-len(raw)));wrappers=append(raw,bytes(160),16);helper=append(raw,code,16);info=append(raw,bytes(56),16);meshAt=append(raw,(model/'mesh.bin').read_bytes(),16);vis=append(raw,b.r.read(489),16);visDL,visPose=u('>2I',b.r.read(489),0xcba0);pack_into('>11I2fb3x',raw,info,info,orig[2]-v[2],orig[3]-v[2],meshAt,m['display'],m['poseOffset'],m['bones'],m['frames'],vis,visDL,visPose,.60,1.,0)
for j,name in enumerate(('update','draw','voice','randomVoice')):
 origin=wrappers+j*40;delta=info-origin-16;assert -32768<=delta<32768;target=helper+symbol[name];reg=0x27e60000 if j<2 else 0x27e70000;pack_into('>10I',raw,origin,0x27bdffe0,0xafbf001c,0x04110001,0,reg|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
patches=[]
for at in range(0,ts,4):
 word=u('>I',raw,at)[0]
 if word>>26!=3:continue
 target=0x80000000|((word&0x3ffffff)<<2)
 if target not in(0x800b8c4c,0x801a073c):continue
 which=2 if target==0x800b8c4c else 3;pack_into('>I',raw,at,0x0c000000|((v[2]+wrappers+which*40)&0xfffffff)//4);rel=0x44000000|at
 if rel not in records:records.append(rel)
 patches.append({'offset':at,'original':target,'kind':which})
pack_into('>2I',raw,profile+24,v[2]+wrappers,v[2]+wrappers+40);instance=0x500+2*m['bones']*64;pack_into('>I',raw,profile+12,instance);ft=pack('>5I',ts,ds,len(raw)-ts-ds,0,len(records))+pack('>'+str(len(records))+'I',*records);ft+=bytes(-(len(ft)+4)%16);raw+=ft+pack('>I',len(ft)+4);vr=place(b,slot,raw);pack_into('>2I',b.code,ent,*vr);pack_into('>I',b.code,ent+12,v[2]+len(raw));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data);report={'slot':slot,'vram':v[2],'profile':profile,'info':info,'wrappers':wrappers,'helper':helper,'symbols':symbol,'voices':patches,'instance':instance,'overlayBytes':len(raw),'wario':m,'banditFlag':32,'pitch':.6,'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest()};(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
