"""Append Graggle to the cumulative PAL build, preserving existing NPC overlays."""
from pathlib import Path
from struct import pack, pack_into, unpack_from as u
import sys, json, hashlib, subprocess, re

T = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(T/p) for p in ('pikmin','layton','brundle-labor','doctor')]
from build_native import Builder, append, headers, get_command, write_scene, romio
from reader import place
from build import object_text
from quest_dialogue import encode
from spatial import Collision
import mesh

source, rig, out = map(Path, sys.argv[1:])
out.mkdir(exist_ok=True, parents=True)
b = Builder(source.read_bytes())
model = json.loads((rig/'rigged.json').read_text())
groups = {('Eye',str(rig/p['texture'])):p['triangles'] for p in model['parts']}
raw, display, report = mesh.convert(groups, True, shared_joints=False, bone_count=len(model['bones']))
raw = bytearray(raw)
pose = append(raw,b'',16)
for name in ('Idle','Walk','Talk'):
    for frame in model['animations'][name]:
        for matrix in frame:
            for col in range(4):
                for row in range(3):
                    raw += pack('>h',round(matrix[row][col]*(16384 if col<3 else 16)))

bank, table = b.r.read(41), b.r.read(46)
messages = {}
for at in range(0,len(table)-8,8):
    tid, kind, start, end = u('>HHI4xI',table,at)
    if tid == 0xffff: break
    messages[tid] = (kind,bytes(bank[start&0xffffff:end&0xffffff]))
tid = next(n for n in range(0x2f00,0x3000) if n not in messages)
text = ('Oh wowie! Das sieht gar nicht gut aus. Dem Sumpf geht es echt ganz schön schlecht. '
        'Donnerwetter. Das ist gar nicht gut für die Natur. '
        'Und jetzt versperrt auch noch ein riesiger Oktorok den Weg. '
        'Am liebsten würde ich da einfach hingehen und überall hin gragglen. '
        'Ja, denn es ist wieder Graggle-Zeit und dann graggle ich diesen Oktorok weg. '
        'Oh Mann, was eine Misere!')
font = (T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
widths = [float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
pages, lines = [], []
for sentence in re.split(r'(?<=[.!?]) +',text):
    rows, line = [], b''
    for word in encode(sentence).split():
        candidate = line+(b' ' if line else b'')+word
        if sum(widths[c-32] for c in candidate)>218 and line:
            rows.append(line); line=word
        else: line=candidate
    if line: rows.append(line)
    if len(lines)+len(rows)>4 and lines:
        pages.append(b'\x11'.join(lines)); lines=[]
    assert len(rows)<=4
    lines += rows
if lines: pages.append(b'\x11'.join(lines))
addition=(0,messages[0x2937][1][:11]+b'\x10'.join(pages)+b'\x19\xbf')
content, index, ordered = bytearray(),bytearray(),[]
for key,value in messages.items():
    if key==0xfffc: ordered.append((tid,addition))
    ordered.append((key,value))
for key,(kind,msg) in ordered:
    index+=pack('>HHI',key,kind,0x07000000|len(content))
    content+=msg.ljust((len(msg)+3)&~3,b'\0')
index+=pack('>HHI',0xffff,0,0x07000000|len(content))
before=b.r.entries[46][:2]
after=place(b,46,index,compress=False)
for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),
                        (0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
    value=lambda n: (((n+0x8000)>>16) if opcode>>26==15 else n)&65535
    assert u('>I',b.code,off)[0]==opcode|value(before[which])
    pack_into('>I',b.code,off,opcode|value(after[which]))

obj=out/'actor.o'
subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown',
    '-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float',
    '-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2',
    '-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(T/'graggle/actor.c')],check=True)
code,symbol=object_text(obj)
ts=(160+len(code)+15)&~15
data=bytearray(ts); data[160:160+len(code)]=code
profile=append(data,bytes(32),16); info=append(data,bytes(84),16)
script=append(data,pack('>BH',14,tid)+bytes([12,18,16]),4)
mat=append(data,raw,16)
pack_into('>4I',data,info,mat-info,display,pose,len(model['bones']))
pack_into('>2I',data,info+16,*[script-info]*2)
pack_into('>2H',data,info+24,tid,tid)
pack_into('>3I',data,info+28,*[len(model['animations'][n]) for n in ('Idle','Walk','Talk')])
collider=bytearray(b.r.read(281)[0xe70:0xe9c]);pack_into('>3h',collider,32,12,59,0)
data[info+40:info+84]=collider
base,actor=0x80df0000,0x53
entry=0x109b20+actor*32
assert b.code[entry:entry+32]==bytes(32)
for j,name in enumerate(('init','destroy','update','draw')):
    origin=j*40;delta=info-origin-16;assert -32768<=delta<32768
    target=160+symbol[name]
    pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,
              0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
size=0x1e0+2*len(model['bones'])*64
pack_into('>HBBIHHI4I',data,profile,actor,4,0,0x19,1,0,size,*(base+j*40 for j in range(4)))
data.extend(bytes(-len(data)%16))
footer=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j) for j in (16,20,24,28)])
footer+=bytes(-(len(footer)+4)%16);data.extend(footer+pack('>I',len(footer)+4))
for n in range(0x2b2):
    a,z=u('>2I',b.code,0x109b20+n*32+8)
    assert a==z==0 or not (a<base+len(data) and z>base), (hex(n),hex(a),hex(z))
old=b.r.read(8);oldv=b.r.entries[8][:2]
container=bytearray(old);offset=append(container,data,16)
vr=place(b,8,container,compress=False)
relocated=[]
for n in range(0x2b2):
    at=0x109b20+n*32;start,end=u('>2I',b.code,at)
    if oldv[0]<=start<end<=oldv[1]:
        pack_into('>2I',b.code,at,start+vr[0]-oldv[0],end+vr[0]-oldv[0])
        relocated.append(n)
pack_into('>8I',b.code,entry,vr[0]+offset,vr[0]+offset+len(data),base,base+len(data),0,base+profile,0,0)

placements=[]
for ident in (0x45,0):
    room,pos,yaw=2,(3800,15,-1300),-32768
    v=u('>2I',b.code,0x11e980+ident*16)
    ss=next(n for n,e in enumerate(b.r.entries) if e[:2]==v)
    s=bytearray(b.r.read(ss)); col=Collision(s); assert col.safe(*pos,room)
    _,_,rp=get_command(s,0,4)
    rv=u('>2I',s,rp+room*8);rs=next(n for n,e in enumerate(b.r.entries) if e[:2]==rv)
    r=bytearray(b.r.read(rs))
    encoded=((round(yaw*360/65536)%360)<<7)|127;encoded=(encoded+32768)%65536-32768
    extra=pack('>H6hH',actor,*pos,7,encoded,127,0)
    lists={}
    for at,op,n,ptr in list(headers(r,3)):
        if op!=1:continue
        p=ptr&0xffffff
        if p not in lists: lists[p]=append(r,r[p:p+n*16]+extra,4)
        r[at+1]=n+1;pack_into('>I',r,at+4,0x03000000|lists[p])
    roomvr=place(b,rs,r)
    for at,op,n,ptr in list(headers(s,2)):
        if op==4:pack_into('>2I',s,(ptr&0xffffff)+room*8,*roomvr)
    write_scene(b,ident,place(b,ss,s))
    placements.append({'scene':ident,'sceneSlot':ss,'roomSlot':rs,'position':pos,'yaw':yaw})
bankv=b.r.entries[41][:2]
assert place(b,41,content,grow=False,compress=False)[0]==bankv[0]
place(b,49,b.code,grow=False)
romio.repair_checksum(b.r.data)
(out/'final.z64').write_bytes(b.r.data)
report.update(sourceTriangles=7948,rigTriangles=model['triangles'],heightWorld=64,bones=len(model['bones']),
    instanceBytes=size,overlayBytes=len(data),relocatedActors=relocated,textId=f'0x{tid:04X}',
    dialogue=text,pages=len(pages),placements=placements,
    sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),targetSHA256=hashlib.sha256(b.r.data).hexdigest())
(out/'build.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps(report,indent=2,ensure_ascii=False))
