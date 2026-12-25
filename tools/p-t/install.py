"""Install P & T on the dry south walkway of the Zora Hall."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,re,subprocess,hashlib,os
D=Path(__file__).resolve().parent
T=D.parent
sys.path[:0]=[str(T/p)for p in ('layton','brundle-labor','doctor')]
from build_native import Builder,append,romio,headers,write_scene
from reader import place
from build import object_text
from quest_dialogue import text_body
from helpers import polygon_floor
src,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
source=src.read_bytes()
assert hashlib.sha256(source).hexdigest()=='0a00defe0093d044e0351301d786422670692d8637b0ad2f2405ce504583147e'
b=Builder(source)
blocks=[x.splitlines() for x in (D/'witze.txt').read_text().strip().split('\n\n')]
texts=list(dict.fromkeys(sum(blocks,[])))
bank,table=b.r.read(41),b.r.read(46);messages={}
for at in range(0,len(table)-8,8):
 tid,kind,s,end=u('>HHI4xI',table,at)
 if tid==0xffff:break
 messages[tid]=(kind,bytes(bank[s&0xffffff:end&0xffffff]))
ids=[n for n in range(0x3000,0x3f00)if n not in messages][:len(texts)]
font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];width=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
lookup=dict(zip(texts,ids))
add={}
for tid,line in zip(ids,texts):
 body=text_body(line[2:],[v*1.11 for v in width])
 if line==blocks[3][0]:
  body=body[:-2]+b'\x11\xc2\x02Ja\x11Nein\x00\xbf'
 add[tid]=(0,messages[0x2937][1][:11]+(b'\x01P\x00 ' if line[0]=='P' else b'\x05T\x00 ')+body)
# Both existing Zora Hall variants. Preserve the mask-specific lines after the aside.
aside=[
 'Diese Comedians da vorne. Zwei Komiker, die halten sich für lustig.',
 'Der Kleine erzählt einen Witz. Der Große erklärt ihn. Dann besprechen sie, ob er lustig war.',
 'Moment mal! Die liefern den Witz, die Kritik und das Gelächter gleich mit.',
 'Wozu brauchen die dann noch ein Publikum?',
 'Wie eigenartig.'
]
for key in ('Fp','Fg'):
 tid=json.loads((T/'doctor/metadata.json').read_text())['messages']['ids'][key][0]
 kind,old=messages[tid]
 assert b'Ein ganzes Volk' in old and old.rstrip(b'\0').endswith(b'\x19\xbf')
 messages[tid]=(kind,old.rstrip(b'\0')[:-2]+b'\x10'+b'\x10'.join(text_body(t,width)[:-2] for t in aside)+b'\x19\xbf')
content,index,ordered=bytearray(),bytearray(),[]
for key,value in messages.items():
 if key==0xfffc:ordered+=list(add.items())
 ordered.append((key,value))
for key,(kind,msg)in ordered:index+=pack('>HHI',key,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 value=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
 assert u('>I',b.code,off)[0]==opcode|value(before[which]);pack_into('>I',b.code,off,opcode|value(after[which]))
assets=T.parent/'assets/P-T-Modellprobe/N64'
meta=json.loads((assets/'modelle.json').read_text())
room=bytearray(b.r.read(1344))
scene=bytearray(b.r.read(1343))
floor=polygon_floor(scene)
actor=0x5a
extra=bytearray()
for role,x in enumerate((300,362)):
 z=738
 assert all(abs(floor(x+dx,0,z+dz))<1 for dx in (-20,0,20) for dz in (-18,0,18))
 extra+=pack('>H6hH',actor,x,0,z,7,(12 if not role else 348)*128-(65536 if role else 0),127,role)
for at,op,n,ptr in list(headers(room)):
 if op==1:
  p=ptr&0xffffff
  off=append(room,room[p:p+16*n]+extra,16)
  pack_into('>BB2xI',room,at,1,n+2,0x03000000|off)
offsets=[append(room,(assets/(name+'.bin')).read_bytes(),16) for name in 'PT']
old=pack('>2I',*b.r.entries[1344][:2])
assert old in scene
scene=scene.replace(old,pack('>2I',*place(b,1344,room)))
write_scene(b,0x33,place(b,1343,scene))
obj=out/'duo.o'
subprocess.run([os.environ.get('ZIG','zig'),'-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(D/'duo.c')],check=True)
code,symbol=object_text(obj)
raw=bytearray(160)+code
profile=append(raw,bytes(32),16)
info=append(raw,bytes(72),16)
base=0x80e00000
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;delta=info-origin-16;target=160+symbol[name]
 pack_into('>10I',raw,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
pack_into('>HBBIHHI4I',raw,profile,actor,4,0,0x18,1,0,0x158,*(base+i*40 for i in range(4)))
scripts=[]
for d in range(3):
 for repeat in range(2):
  for role in range(2):
   def say(lines):
    return b''.join(pack('>BBHB',0x18 if (s[0]=='T')==role else 0x17,14,lookup[s],12)for s in lines)
   yes=say(blocks[4])+b'\x12\x10'
   script=(b'' if repeat else say(blocks[d]))+say(blocks[3])+pack('>B3h',5,0,len(yes),0)+yes+say(blocks[5])+b'\x12\x10'
   scripts.append(append(raw,script)-info)
pack_into('>16I4H',raw,info,*offsets,*(int(meta[n]['address'],16)for n in 'PT'),*scripts,*(lookup[g[0]] for g in blocks[:4]))
raw.extend(bytes(-len(raw)%16))
raw+=pack('>9I',profile,len(raw)-profile,0,0,4,*[0x82000000+j for j in (16,20,24,28)])+bytes(8)+pack('>I',48)
# Stream the small actor from a separate aligned subrange after the German bank terminator.
start=append(content,raw,16)
v,end=place(b,41,content,grow=False,compress=False)
assert end<=min(e[0]for e in b.r.entries if e[0]>v)
ent=0x109b20+actor*32
assert not any(b.code[ent:ent+32])
pack_into('>8I',b.code,ent,v+start,end,base,base+len(raw),0,base+profile,0,0)
place(b,49,b.code,grow=False)
romio.repair_checksum(b.r.data)
(out/'final.z64').write_bytes(b.r.data)
print(ids,offsets,hex(v+start),b.report)
# Optional shortcut. Leave every existing entrance to Zora Hall intact.
sc=bytearray(scene)
off,n,ptr=next((a,k,p&0xffffff)for a,o,k,p in headers(sc,2)if o==0)
entry,mapping=next((a,p&0xffffff)for a,o,k,p in headers(sc,2)if o==6)
assert n==9 and b.code[0x11f6d4:0x11f6d8].hex()=='2d064102'
spawn=pack('>H6hH',0,322,0,791,7,-32768,127,0xdff)
sc[off+1]+=1
pack_into('>I',sc,off+4,0x02000000|append(sc,sc[ptr:ptr+n*16]+spawn,4))
pack_into('>I',sc,entry+4,0x02000000|append(sc,sc[mapping:mapping+n*2]+bytes((n,0)),4))
write_scene(b,0x33,place(b,1343,sc))
pack_into('>BBH',b.code,0x11f6d4,0x33,n,0x0102)
place(b,49,b.code,grow=False)
romio.repair_checksum(b.r.data)
(out/'test.z64').write_bytes(b.r.data)
