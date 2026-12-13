"""Append a private piano encore to the original PAL Mask Salesman overlay."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,subprocess,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor'),str(T/'doctor')]
from build_native import Builder,append,add_dma,romio
from reader import place
from build import object_text
src,music,ui,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);b=Builder(src.read_bytes())
manifest=json.loads((music/'music.json').read_text());score=(music/'score.bin').read_bytes();assert len(score)==manifest['noteAttacks']*8
# Sequence0x63 already uses the exact original font19; override only during the gag.
f=0x132cd0+u('>H',b.code,0x132cd0+0x63*2)[0];assert b.code[f:f+2]==bytes([1,19])
seq=(music/'Song-of-Healing-Klavier-Eskalation.aseq').read_bytes();payload=seq.ljust((len(seq)+15)&~15,b'\0');physical=0
obj=out/'encore.o';subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'healing-encore/runtime.c')],check=True)
text,symbols=object_text(obj)
ent=0x109b20+0x1b5*32;v=u('>8I',b.code,ent);slot=next(j for j,e in enumerate(b.r.entries)if e[:2]==v[:2]);assert slot==418 and v[2]==0x80ab5560
old=b.r.read(slot);foot=len(old)-u('>I',old,len(old)-4)[0];ts,ds,rs,bs,nr=u('>5I',old,foot);records=old[foot+20:foot+20+nr*4];profile=v[5]-v[2];original=u('>4I',old,profile+16)
assert original==(0x80ab678c,0x80ab69b8,0x80ab69f8,0x80ab6cb8),tuple(hex(x)for x in original)
raw=bytearray(old[:foot]);assert v[3]-v[2]>=len(raw);raw.extend(bytes(v[3]-v[2]-len(raw)))
wrappers=append(raw,bytes(160),16);info=append(raw,bytes(64),16);helper=append(raw,text,16);events=append(raw,score,16);uiAt=append(raw,ui.read_bytes(),16);seqAt=append(raw,payload,16);state=append(raw,bytes(33024),16)
pack_into('>16I',raw,info,info,state,*[n-v[2]for n in original],wrappers+120,events,len(score)//8,physical,len(payload),round(manifest['durationSeconds']*1000),0x1a90,uiAt,0x2f8d,0x2f8e)
for j,name in enumerate(('encore_init','encore_destroy','encore_update','encore_draw')):
 origin=wrappers+j*40;delta=info-origin-16;assert -32768<=delta<32768;target=helper+symbols[name]
 pack_into('>10I',raw,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
pack_into('>4I',raw,profile+16,*(v[2]+wrappers+j*40 for j in range(4)))
ft=pack('>5I',ts,ds,len(raw)-ts-ds,0,nr)+records;ft+=bytes(-(len(ft)+4)%16);raw+=ft+pack('>I',len(ft)+4)
vr=place(b,slot,raw,compress=False);physical=b.r.entries[slot][2]+seqAt;pack_into('>I',raw,info+36,physical);b.r.data[b.r.entries[slot][2]:b.r.entries[slot][2]+len(raw)]=raw;pack_into('>2I',b.code,ent,*vr);pack_into('>I',b.code,ent+12,v[2]+len(raw));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data)
report={'actor':0x1b5,'slot':slot,'vram':v[2],'profile':profile,'wrappers':wrappers,'helper':helper,'info':info,'state':state,'stateBytes':33024,'scoreEvents':len(score)//8,'scoreBytes':len(score),'uiBytes':len(ui.read_bytes()),'uiOffset':uiAt,'scoreWorkPerBuffer':16384,'sequenceId':0x63,'sequenceDMA':slot,'sequencePhysical':physical,'sequenceOverlayOffset':seqAt,'sequenceBytes':len(payload),'durationMs':round(manifest['durationSeconds']*1000),'font':19,'program':6,'symbols':symbols,'overlayBytes':len(raw),'originalCallbacks':original,'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest()};(out/'build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
