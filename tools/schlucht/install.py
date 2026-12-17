"""Install Unter Null over the released PAL 1.1 patch, commit 19c88d4."""
import argparse
import hashlib
import json
from pathlib import Path
from struct import pack, pack_into, unpack_from
import os
import subprocess
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'brundle-labor'))
from build_native import (Builder, append, romio, command, wrap_dl, new_collision,
                          write_scene, CODE_VRAM, TABLE, ENTRANCE_TABLE)
from build import object_text
import model

BASE = '5bc019aae7bd0f9c2a2712a7211dd19d24ef23700ec370129d6f6e35910dfb2a'
SLOT, SCENE, GROUP, ACTOR, BASE_VRAM = 418, 6, 13, 0x58, 0x80e80000
ACTOR_ENTRY = 0x109b20 + 32*ACTOR
ENTRY = ENTRANCE_TABLE + GROUP*12
LABEL = 0x130280
SOUTH = 0x11f6d4
# x,y,z, radius, iris. Leave large pockets of empty sky between clusters.
EYES = [
    (184,825,3390,98,'violet'),(-202,1330,3650,138,'blue'),
    (260,1100,2880,73,'ice'),(-255,625,2435,84,'green'),
    (36,997,2110,211,'blue'),(312,557,2290,74,'amber'),
    (-353,1110,1740,125,'violet'),(-103,580,1640,44,'green'),
    (440,1240,1435,97,'ice'),(-234,541,1090,97,'amber'),
    (32,1440,615,206,'ice'),(232,918,1020,102,'violet'),
    (142,1160,206,58,'green'),(-293,1840,395,102,'blue'),
    (-180,1650,-410,169,'violet'),(284,1370,-584,133,'amber'),
    (-189,1170,-888,66,'ice'),(210,515,-1360,112,'green'),
    (-159,1640,-1535,287,'blue'),(248,510,-1960,89,'amber'),
    (-130,978,-2510,222,'green'),(95,799,-2920,73,'violet'),
    (-206,663,-3400,79,'blue'),(181,1290,-3770,196,'amber'),
    (75,525,-4240,59,'ice'),(-289,1110,-4710,110,'violet'),
    (233,653,-5100,142,'blue'),(-155,1450,-5590,207,'green'),
    (-114,365,-5970,60,'amber'),(117,860,-6240,153,'ice')
]

def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_overlay(glb, out, cast=None):
    obj = out/'gaze.o'
    subprocess.run([os.environ.get('ZIG','/tmp/brundle-zig/ziglang/zig'),'-cc1',
        '-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32',
        '-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls',
        '-mrelocation-model','static','-emit-obj','-Os','-ffreestanding','-fno-jump-tables',
        *(['-DENCOUNTER'] if cast else []),'-o',str(obj),'-x','c',str(HERE/'gaze.c')],check=True)
    text, symbols = object_text(obj)
    data = bytearray(160)+text
    size = 0x5400 if cast else 0x170 + 2*64*len(EYES)
    profile = pack('>HBBIHHI4I',ACTOR,1,0,0x30,1,0,size,*(BASE_VRAM+j*40 for j in range(4)))
    ts = append(data,profile,16)
    bank = bytearray(12)
    for x,y,z,r,c in EYES:
        bank += pack('>4hI',x,y,z,r,model.IRIS[c])
    if cast:
        assert append(bank,cast,16)==384
    rings = model.source_rings(glb)
    near,hi = model.eye(bank,rings,16)
    far,lo = model.eye(bank,rings,8)
    pack_into('>III',bank,0,near,far,len(EYES))
    base = append(data,bank,16)
    for j,name in enumerate(('init','destroy','update','draw')):
        pos = j*40
        offset = base-pos-16
        target = 160+symbols[name]
        assert 0<offset<32768 and 160<=target<ts
        pack_into('>10I',data,pos,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|offset,
                  0x04110000|((target-pos-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
    data += bytes(-len(data)%16)
    data += pack('>12I',ts,len(data)-ts,0,0,4,*[0x82000000|i for i in (16,20,24,28)],0,0,48)
    return data,ts,dict(eyes=len(EYES),irisCounts={c:sum(row[4]==c for row in EYES) for c in model.IRIS},
                        nearTriangles=hi,farTriangles=lo,sourceSHA256=model.EYE_SHA,
                        instanceBytes=size,overlayBytes=len(data),bankBytes=len(bank))


def make_room(darker=False):
    room = bytearray(7*8)
    dl, col, report = model.canyon(room, darker)
    seg = 0x03000000
    display = seg | append(room,pack('>2I',seg|dl,0),8)
    shape = seg | append(room,pack('>BB2xII',0,1,display,display+8))
    actor = seg | append(room,pack('>H6hH',ACTOR,0,0,0,7,127,127,0),4)
    cmds = [command(0x16,0,26),command(8),command(0x12,0,0x01010000),
            command(0x10,0,0xffff0000),command(0xa,0,shape),command(1,1,actor),command(0x14)]
    room[:56] = b''.join(cmds)
    room += bytes(-len(room)%16)
    return room,col,report


def make_scene(room_range, col):
    scene = bytearray(11*8)
    seg = 0x02000000
    room = seg | append(scene,pack('>2I',*room_range))
    spawn = seg | append(scene,pack('>H6hH',0,*model.SPAWN,7,(180<<7)|127,127,0x0dff))
    spawn_map = seg | append(scene,bytes([0,0]))
    exits = seg | append(scene,pack('>H',0xd810),2)
    # No sky, sunlight or song. Crimson reflected light and a pale overhead key.
    light = pack('>3B3b3B3b3B3B2H',83,55,66, -45,85,40, 139,126,150,
                 20,-75,-58, 155,14,18, 0,0,0, 0x4000+995,5400)
    lights = seg | append(scene,light)
    header = new_collision(scene,col)
    surfaces = append(scene,pack('>4I',0,0,0x100,0))
    pack_into('>I',scene,header+28,seg|surfaces)
    cmds = [command(0x15,0,0x137f),command(4,1,room),command(3,0,seg|header),
            command(6,0,spawn_map),command(7,0,2),command(0,1,spawn),
            command(0x11,2,0x100),command(0x13,0,exits),command(0xf,1,lights),
            command(0x1b),command(0x14)]
    scene[:88] = b''.join(cmds)
    scene += bytes(-len(scene)%16)
    return scene


def install(source, glb, out, preview=False):
    out.mkdir(exist_ok=True,parents=True)
    b = Builder(source.read_bytes())
    assert sha(b.source)==BASE
    room, col, stats = make_room()
    actor, ts, info = make_overlay(glb,out)
    start, end, phys, flag = b.r.entries[SLOT]
    assert (start,end,phys,flag) == (0x0615d000,0x061788b0,0x052f8180,0)
    room_range = end,end+len(room)
    scene = make_scene(room_range,col)
    scene_range = room_range[1],room_range[1]+len(scene)
    data = room+scene+actor
    assert end+len(data)<=min(v for v,*_ in b.r.entries if v>=end)
    tail = phys+end-start
    assert tail+len(data)<=min(p for v,w,p,q in b.r.entries if p>=tail)
    assert not any(b.source[tail:tail+len(data)])
    # Keep the original subfile byte-for-byte, extend only its uncompressed
    # mapping. The PAL DMA directory has no spare slots before the terminator.
    b.r.data[tail:tail+len(data)] = data
    b.entry(SLOT,(start,end+len(data),phys,0))
    code = b.code
    assert code[TABLE+SCENE*16:TABLE+SCENE*16+16] == bytes(16)
    assert code[ACTOR_ENTRY:ACTOR_ENTRY+32] == bytes(32)
    assert code[ENTRY:ENTRY+8] == bytes(8)
    assert code[LABEL:LABEL+13] == b'Z2_TENMON_DAI'
    write_scene(b,SCENE,scene_range)
    pack_into('>6I',code,ACTOR_ENTRY,scene_range[1],end+len(data),BASE_VRAM,
              BASE_VRAM+len(actor),0,BASE_VRAM+ts)
    # A formerly empty entrance group. It has no trigger in the regular world.
    pack_into('>2I',code,ENTRY,0x01000000,CODE_VRAM+LABEL)
    pack_into('>IBBH',code,LABEL,CODE_VRAM+LABEL+4,SCENE,0,0x0102)
    if preview:
        assert code[SOUTH:SOUTH+4].hex()=='2d064102'
        pack_into('>BBH',code,SOUTH,SCENE,0,0x0102)
    b.place(49,code,grow=False)
    romio.repair_checksum(b.r.data)
    (out/'final.z64').write_bytes(b.r.data)
    stats.update(info)
    stats.update(baseSHA256=BASE,targetSHA256=sha(b.r.data),sceneId=SCENE,entrance=GROUP<<9,
                 actorId=ACTOR,previewSouthGate=preview,roomRange=room_range,sceneRange=scene_range,
                 dma=SLOT,dmaPrefixBytes=end-start,contentSHA256=sha(data))
    (out/'build.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source','glb','out'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--preview',action='store_true')
    install(**vars(parser.parse_args()))
