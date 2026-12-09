"""Install Brundle's house and separate laboratory in the PAL Rev. 1 project ROM."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
from struct import pack, pack_into, unpack_from
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'doctor'), str(HERE.parent/'joko-klaas')]
from build import Builder
from export_bps import cumulative_patch
from helpers import batches, headers, tri_bits
import romio

BASE = '9eef08fbb47a996a68ecdb61945dce65024643345f32023d491ede2b5404ac03'
CLEAN = 'f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'
TABLE = 0x11e980
ENTRANCE_TABLE = 0x120400
CODE_VRAM = 0x800a5fe0
WINTER = (0x50, 1438, 1439)
SPRING = (0x5a, 1467, 1468)
HOUSE_CENTER = (180, 19, -120)
HOUSE_SCALE = 7 / 9


def house_point(point):
    return tuple(round(center + (value - old) * HOUSE_SCALE)
                 for center, value, old in zip(HOUSE_CENTER, point, (-390, 28, 600)))


HOUSE_DOOR = house_point((-480, 28, 780))
HOUSE_RETURN = (110, 22, 65)


def house_model(source):
    return {'materials': source['materials'],
            'faces': [(name, [(*house_point(v[:3]), *v[3:]) for v in triangle])
                      for name, triangle in source['faces']]}


def append(segment, data, alignment=4):
    segment.extend(bytes(-len(segment) % alignment))
    offset = len(segment)
    segment.extend(data)
    return offset


def command(op, count=0, param=0):
    return pack('>BB2xI', op, count, param)


def segment_ptr(segment, offset):
    assert 0 <= offset < 0x1000000
    return (segment << 24) | offset


def get_command(data, offset, opcode):
    while data[offset] != 0x14:
        op, count, ptr = unpack_from('>BB2xI', data, offset)
        if op == opcode:
            return offset, count, ptr & 0xffffff
        offset += 8
    raise ValueError(f'Command {opcode:x} absent')


def door(x, y, z, degrees, exit_index):
    # Raw X/Z rotations carry the framed door's one-based exit list indices.
    assert 0 <= exit_index < 127
    rot = (exit_index+1) << 7
    return pack('>H3h3HH', 0x6005, x, y, z, rot | 7, (degrees << 7) | 127, rot | 127, 0x0381)


def model(room, src, cache, segment=3, vertex_pack=None):
    groups = defaultdict(list)
    for name, corners in src['faces']:
        a, b, c = [v[:3] for v in corners]
        u = [b[i]-a[i] for i in range(3)]
        v = [c[i]-a[i] for i in range(3)]
        if any(u[i]*v[j] != u[j]*v[i] for i, j in ((0,1),(0,2),(1,2))):
            groups[name].append(corners)
    calls = []
    bptr = lambda addr: segment_ptr(segment, addr)
    for name, faces in groups.items():
        rgba, _ = src['materials'][name]
        rgba = bytes.fromhex(rgba) if rgba is not None else bytes([255]) * 4096
        if rgba not in cache:
            pixels = [((r>>3)<<11)|((g>>3)<<6)|((b>>3)<<1)|1 for r,g,b,a in zip(*[iter(rgba)]*4)]
            cache[rgba] = append(room, pack('>1024H', *pixels), 16)
        commands = [
            (0xe7000000,0), (0xe3001001,0), (0xd9fdffff,0),
            (0xfc127fff,0xfffff239), (0xd7000002,0xffffffff),
            (0xfd100000,bptr(cache[rgba])), (0xe2001e01,0), (0xf5100000,0x07000000),
            (0xe6000000,0), (0xf3000000,0x073ff100), (0xe7000000,0),
            (0xf5101000,0x00014050), (0xf2000000,0x0007c07c),
        ]
        for vertices, faces in batches(faces):
            if vertex_pack is None:
                contents = b''.join(pack('>3hH2h4B',*v[:3],0,*v[3:5],*v[5:8],255) for v in vertices)
                address = bptr(append(room, contents, 16))
            else:
                address = vertex_pack(vertices)
            commands.append((0x01000000|(len(vertices)<<12)|(len(vertices)<<1),address))
            for i in range(0,len(faces),2):
                first = tri_bits(*faces[i])
                if i+1 == len(faces):
                    commands.append((0x05000000|first,0))
                else:
                    commands.append((0x06000000|first,tri_bits(*faces[i+1])))
        commands.append((0xdf000000,0))
        calls.append((0xde000000,bptr(append(room,b''.join(pack('>2I',*cmd) for cmd in commands),8))))
    return append(room,b''.join(pack('>2I',*call) for call in calls)+pack('>2I',0xdf000000,0),8)


def wrap_dl(room, commands):
    return append(room,b''.join(pack('>2I',*cmd) for cmd in [*commands,(0xdf000000,0)]),8)


def matrix_translation(x):
    integers = [1,0,0,0,0,1,0,0,0,0,1,0,x,0,0,1]
    return pack('>16h16H',*integers,*([0]*16))


def make_lab_room(geometry):
    room = bytearray(8*7)
    cache = {}
    fixtures = model(room,geometry['lab'],cache)
    pod = model(room,geometry['pod'],cache)
    shift = append(room,matrix_translation(190),16)
    root = wrap_dl(room,[(0xde000000,0x03000000|fixtures),(0xde000000,0x03000000|pod),
                        (0xda380000,0x03000000|shift),(0xde000000,0x03000000|pod),(0xd8380002,64)])
    shape = append(room,bytes(12),4)
    display = append(room,pack('>2I',0x03000000|root,0),8)
    pack_into('>BB2xII',room,shape,0,1,0x03000000|display,0x03000000|(display+8))
    actor = append(room,door(-100,0,200,180,0),4)
    cmds = [command(0x16,0,4),command(0x08),command(0x12,0,0x01010000),command(0x10,0,0xffff0300),
            command(0x0a,0,0x03000000|shape),command(1,1,0x03000000|actor),command(0x14)]
    room[:len(cmds)*8] = b''.join(cmds)
    return room


class Collision:
    def __init__(self):
        self.vertices = []
        self.index = {}
        self.polygons = []
        self.surface = 0

    def triangles(self, points, faces):
        for face in faces:
            corners = [tuple(points[i]) for i in face]
            ids = []
            for v in corners:
                if v not in self.index:
                    self.index[v] = len(self.vertices)
                    self.vertices.append(v)
                ids.append(self.index[v])
            a,b,c = corners
            ab = [b[i]-a[i] for i in range(3)]
            ac = [c[i]-a[i] for i in range(3)]
            n = [ab[i]*ac[j]-ab[j]*ac[i] for i,j in ((1,2),(2,0),(0,1))]
            length = math.sqrt(sum(x*x for x in n))
            assert length > 0
            normal = [round(x*32767/length) for x in n]
            distance = -round(sum(x*y for x,y in zip(normal,a))/32767)
            self.polygons.append((self.surface,*ids,*normal,distance))

    def quad(self, *points):
        self.triangles(points,[(0,1,2),(0,2,3)])

    def box(self, lo, hi, gap=None):
        x,y,z = lo
        X,Y,Z = hi
        a,b,c,d = (x,y,z),(X,y,z),(X,y,Z),(x,y,Z)
        A,B,C,D = (x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)
        self.quad(A,D,C,B)
        self.quad(a,A,B,b)
        self.quad(b,B,C,c)
        self.quad(d,D,A,a)
        if gap is None:
            self.quad(c,C,D,d)
        else:
            left,right=gap
            self.quad(c,C,(right,Y,Z),(right,y,Z))
            self.quad((left,y,Z),(left,Y,Z),D,d)


def new_collision(data, collision):
    vs = append(data,b''.join(pack('>3h',*v) for v in collision.vertices))
    ps = append(data,b''.join(pack('>4H4h',*p) for p in collision.polygons))
    surfaces = append(data,pack('>2I',0,0))
    camera = append(data,pack('>2hI',1,0,0))  # CAM_SET_NORMAL0
    lo = [min(v[i] for v in collision.vertices) for i in range(3)]
    hi = [max(v[i] for v in collision.vertices) for i in range(3)]
    return append(data,pack('>6hH2xIH2xIIIH2xI',*lo,*hi,len(collision.vertices),0x02000000|vs,
                            len(collision.polygons),0x02000000|ps,0x02000000|surfaces,0x02000000|camera,0,0))


def extend_collision(data, header, extra):
    vc,vp,pc,pp,sp = unpack_from('>H2xIH2xII',data,header+12)
    assert vc+len(extra.vertices)<8192
    old_vs = bytes(data[(vp&0xffffff):(vp&0xffffff)+6*vc])
    old_ps = bytes(data[(pp&0xffffff):(pp&0xffffff)+16*pc])
    original_faces = list(range(0,len(old_ps),16))
    count = 1+max(unpack_from('>H',old_ps,k)[0] for k in original_faces)
    old_surfaces = bytes(data[(sp&0xffffff):(sp&0xffffff)+count*8])
    vs = append(data,old_vs+b''.join(pack('>3h',*v) for v in extra.vertices))
    ps = append(data,old_ps+b''.join(pack('>4H4h',count,*(i+vc for i in p[1:4]),*p[4:]) for p in extra.polygons))
    surfaces = append(data,old_surfaces+pack('>2I',0,0))
    pack_into('>H2xIH2xII',data,header+12,vc+len(extra.vertices),0x02000000|vs,
              pc+len(extra.polygons),0x02000000|ps,0x02000000|surfaces)


def lab_collision(pod_scale=1):
    collision = Collision()
    collision.quad((-200,0,-200),(-200,0,200),(200,0,200),(200,0,-200))
    collision.quad((-200,200,-200),(200,200,-200),(200,200,200),(-200,200,200))
    collision.quad((-200,0,-200),(200,0,-200),(200,200,-200),(-200,200,-200))
    collision.quad((-200,0,200),(-200,0,-200),(-200,200,-200),(-200,200,200))
    collision.quad((200,0,-200),(200,0,200),(200,200,200),(200,200,-200))
    collision.quad((-200,0,200),(-130,0,200),(-130,200,200),(-200,200,200))
    collision.quad((-70,0,200),(200,0,200),(200,200,200),(-70,200,200))
    collision.quad((200,0,200),(-200,0,200),(-200,200,200),(200,200,200))
    for x, left, right in ((-72, -57, 65), (118, -63, 59)):
        collision.box(
            (x + round(left * pod_scale), 0, -72 - round(61 * pod_scale)),
            (x + round(right * pod_scale), round(128 * pod_scale), -72 + round(57 * pod_scale)),
        )
    for lo,hi in [
        ((122,0,85),(187,31,185)),((-62,0,155),(-3,40,189)),((19,0,155),(80,40,189)),
        ((-194,0,64),(-147,69,161)),((-11,0,-190),(46,76,-149)), # terminal and power box
    ]:
        collision.box(lo,hi)
    return collision


def make_lab_scene(room_rom, exit_value, source, pod_scale=1):
    scene = bytearray(8*11)
    room = append(scene,pack('>2I',*room_rom))
    spawn = append(scene,pack('>H6hH',0,-100,0,160,7,(180<<7)|127,127,0x0dff))
    spawn_map = append(scene,bytes([0,0]))
    exits = append(scene,pack('>H',exit_value),2)
    _,_,ptr = get_command(source,0,0xf)
    _,count,_ = get_command(source,0,0xf)
    lighting = append(scene,source[ptr:ptr+count*22])
    col = new_collision(scene,lab_collision(pod_scale))
    ptr = lambda off: 0x02000000|off
    cmds = [command(0x15,0,0x0000007f),command(4,1,ptr(room)),command(3,0,ptr(col)),
            command(6,0,ptr(spawn_map)),command(7,0,2),command(0,1,ptr(spawn)),
            command(0x11,2,0x100),command(0x13,0,ptr(exits)),command(0xf,count,ptr(lighting)),
            command(0x1b,0,0),command(0x14)]
    scene[:len(cmds)*8] = b''.join(cmds)
    return scene


def exterior_scene(scene, old_room, new_room, entrance):
    starts = list(headers(scene,2))
    collisions = {ptr&0xffffff for _,op,n,ptr in starts if op==3}
    additions = Collision()
    additions.box(house_point((-570,-31,420)), house_point((-210,28,780)))
    additions.box(house_point((-525,14,779)), house_point((-435,27,832)))
    additions.box(house_point((-570,28,420)), house_point((-210,208,780)),
                  (HOUSE_DOOR[0]-23, HOUSE_DOOR[0]+23))
    for col in collisions:
        extend_collision(scene,col,additions)
    builds = {}
    for off,op,n,ptr in starts:
        offset=ptr&0xffffff
        if op==0x04:
            for i in range(n):
                if unpack_from('>2I',scene,offset+i*8)==old_room:
                    pack_into('>2I',scene,offset+i*8,*new_room)
        if op!=0 or ptr in builds:
            continue
        header_start = max(o for o,code,_,_ in starts if o<=off and code==0x15)
        _,_,original_map = get_command(scene,header_start,6)
        _,_,original_exit = get_command(scene,header_start,0x13)
        later = min(p&0xffffff for _,cmd,count,p in starts if p>>24==2 and (p&0xffffff)>original_exit)
        assert 0 < later-original_exit <= 0x80 and not (later-original_exit)%2
        old_exits = bytes(scene[original_exit:later])
        index = 32
        assert len(old_exits)<=2*index
        new_exits = append(scene,old_exits.ljust(2*index,b'\0')+pack('>H',entrance),2)
        new_spawn = append(scene,bytes(scene[offset:offset+n*16])+pack('>H6hH',0,*HOUSE_RETURN,7,127,127,0x0dff))
        # Return through spawn number 9 in either scene setup.
        old_map = bytes(scene[original_map:original_map+n*2])
        assert n<=9
        new_map = append(scene,old_map+bytes(2*(9-n))+bytes([n,0]),2)
        builds[ptr] = (new_spawn,new_map,new_exits,index)
    indices = set()
    for off,op,n,ptr in starts:
        if op!=0:
            continue
        header_start = max(o for o,code,_,_ in starts if o<=off and code==0x15)
        spawn,entries,exits,idx = builds[ptr]
        indices.add(idx)
        scene[off:off+8] = command(0,n+1,0x02000000|spawn)
        for opcode,offset in ((6,entries),(0x13,exits)):
            address,_,_ = get_command(scene,header_start,opcode)
            scene[address:address+8] = command(opcode,0,0x02000000|offset)
    return indices


def add_exterior_room(room, geometry, winter, exit_index):
    starts = list(headers(room))
    cache = {}
    body = model(room,house_model(geometry['exterior']),cache)
    calls = [(0xde000000,0x03000000|body)]
    if winter:
        snow = model(room,house_model(geometry['snow']),cache)
        calls.append((0xde000000,0x03000000|snow))
    dl = wrap_dl(room,calls)
    shapes = {}
    for off,op,n,ptr in starts:
        addr = ptr&0xffffff
        if op==1:
            actor = append(room,bytes(room[addr:addr+n*16])+door(*HOUSE_DOOR,0,exit_index))
            room[off:off+8] = command(op,n+1,0x03000000|actor)
        if op!=0xa:
            continue
        if addr not in shapes:
            kind,count,ptr,end = unpack_from('>BB2xII',room,addr)
            assert kind==2 and (end-ptr)==count*16
            shape_list = append(room,bytes(room[ptr&0xffffff:end&0xffffff])+
                pack('>4h2I',*house_point((-390,155,600)),290,0x03000000|dl,0),8)
            shapes[addr] = append(room,pack('>BB2xII',kind,count+1,0x03000000|shape_list,
                                           0x03000000|(shape_list+(count+1)*16)))
        room[off:off+8] = command(op,0,0x03000000|shapes[addr])
    return room


def entrance_group(code, group, scratch, debug_label, entries):
    offset = ENTRANCE_TABLE+group*12
    # PAL never reads the debug-name strings in the entrance directory in gameplay.
    # Keep unused scene-table rows intact, as changing them breaks the PAL boot.
    assert code[offset:offset+8] == bytes(8) and code[scratch:scratch+len(debug_label)] == debug_label
    assert len(entries)==2
    for i,(scene,spawn) in enumerate(entries):
        pack_into('>I',code,scratch+i*4,CODE_VRAM+scratch+8+i*4)
        pack_into('>BBH',code,scratch+8+i*4,scene,spawn,0x4102)
    pack_into('>2I',code,offset,0x02000000,CODE_VRAM+scratch)


def add_dma(builder, data, compress=True):
    r = builder.r
    new_slot = len(r.entries)
    at = romio.DMA_OFFSET+new_slot*16
    assert r.data[at:at+32] == bytes(32)
    r.entries.append((0,0,0xffffffff,0xffffffff))
    return new_slot, builder.place(new_slot, data, compress=compress)


def write_scene(builder, scene_id, vrom):
    off=TABLE+scene_id*16
    pack_into('>2I',builder.code,off,*vrom)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('rom',type=Path)
    parser.add_argument('baked',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--clean-rom',type=Path)
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    b=Builder(args.rom.read_bytes())
    assert hashlib.sha256(b.source).hexdigest()==BASE
    r=b.r
    geometry={n:json.loads((args.baked/(n+'.json')).read_text()) for n in ('exterior','snow','lab','pod')}
    entrance_group(b.code,0x0b,0x130490,b"Z2_10YUKIYAMANOMURA\0",[(0x31,0),(0x3a,0)])
    entrance_group(b.code,0x0c,0x130510,b"Z2_10YUKIYAMANOMURA2\0",[(0x50,9),(0x5a,9)])
    room=make_lab_room(geometry)
    lab_room_slot, lab_vrom=add_dma(b,room)
    for variant, lab_id, index in [(WINTER,0x31,0),(SPRING,0x3a,1)]:
        scene_id, scene_dma, room_dma=variant
        scene=bytearray(r.read(scene_dma))
        exterior_room=bytearray(r.read(room_dma))
        old=r.entries[room_dma][:2]
        exit_indices=exterior_scene(scene,old,old,0x1600+(index<<4))
        assert len(exit_indices)==1,exit_indices
        updated_room=add_exterior_room(exterior_room,geometry,index==0,next(iter(exit_indices)))
        new=b.place(room_dma,updated_room)
        for _,cmd,n,pointer in headers(scene,2):
            if cmd==4:
                for i in range(n):
                    offset=(pointer&0xffffff)+i*8
                    if unpack_from('>2I',scene,offset)==old:
                        pack_into('>2I',scene,offset,*new)
        write_scene(b,scene_id,b.place(scene_dma,scene))
        lab_scene=make_lab_scene(lab_vrom,0x1800+(index<<4),r.read(1172))
        slot,lab_scene_vrom=add_dma(b,lab_scene)
        assert b.code[TABLE+lab_id*16:TABLE+(lab_id+1)*16]==bytes(16)
        write_scene(b,lab_id,lab_scene_vrom)
    b.place(49,b.code,False,True)
    romio.repair_checksum(r.data)
    assert len(r.data)==len(b.source)==67108864
    report={'roomBytes':len(room),'roomDma':lab_room_slot,'files':b.report['files'],
            'roomDrawTriangles':len(geometry['lab']['faces'])+2*len(geometry['pod']['faces']),
            'uniquePodTriangles':len(geometry['pod']['faces']),
            'sha256':hashlib.sha256(r.data).hexdigest()}
    (args.output/'test.z64').write_bytes(r.data)
    (args.output/'native-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    if args.clean_rom:
        clean=romio.canonical_rom(args.clean_rom.read_bytes())
        assert hashlib.sha256(clean).hexdigest()==CLEAN
        patch=(HERE.parents[1]/'patches/Telepod-Originalmodell-Komplettpatch.bps').read_bytes()
        new_patch=cumulative_patch(clean,patch,b.source,r.data)
        assert romio.apply_bps(clean,new_patch)==r.data
        (args.output/'Brundle-Labor-Bergdorf.bps').write_bytes(new_patch)


if __name__=='__main__':
    main()
