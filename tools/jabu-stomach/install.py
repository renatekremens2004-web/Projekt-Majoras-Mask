"""Install Jabu-Jabu's stomach on the combined PAL Rev. 1 project build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import pack, pack_into, unpack_from
import sys

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / 'brundle-labor'))
from build_native import (
    CLEAN, Builder, Collision, add_dma, append, command, cumulative_patch,
    get_command, headers, model, new_collision, romio, segment_ptr, write_scene,
)
from build_quest import write_core_and_bank
from build import object_text
from raab_dialogue import install as install_dialogue

from mouth import restore as restore_mouth
from original_room import read_original, collision, adapt_display, throat


PROJECT = 'be174c64f0ce1f0597dac573f609d4ebaf5e3cc22a1385e2aeac1ccb49e91222'
COAST, COAST_SCENE, COAST_ROOM = 0x37, 1351, 1352
STOMACH, STOMACH_SCENE, STOMACH_ROOM = 1, 1560, 1561
JABU_ACTOR, JABU_OVERLAY = 0x1F, 1562
ROOM_ACTOR = 0x31
JABU_DROP = -101
TENTACLE_FRAMES = 16


def build_room(props, original_room, old_room, old_scene):
    room = bytearray(original_room)
    cache = {}
    models = adapt_display(room)
    ramp, extra_collision = throat(room)
    mouth, mouth_faces = restore_mouth(room,old_room,old_scene)
    extra_collision += mouth_faces
    from build_native import wrap_dl
    ramp = segment_ptr(3,wrap_dl(room,[(0xde000000,mouth),(0xde000000,ramp)]))
    for name in ('raab','squid','skeleton','bones'):
        models.append(segment_ptr(3,model(room,props[name],cache)))
    display_array = append(room,pack('>2I',ramp,0),8)
    shape = append(room,pack('>BB2xII',0,1,segment_ptr(3,display_array),segment_ptr(3,display_array+8)))
    actors = []
    for role,x,y,z,yaw in (
        (0,0,0,0,0),
        (8,60,-319,-186,0), (9,-76,-319,-164,0x2000),
        (10,60,-319,-186,0),
    ):
        actors.append(pack('>H6hH',ROOM_ACTOR,x,y,z,7,yaw|127,127,role))
    actor_list = append(room,b''.join(actors))
    commands = [
        command(0x16,0,7),command(0x08,0,0),command(0x12,0,0x01010000),
        command(0x10,0,0xFFFF0100),command(0x0A,0,segment_ptr(3,shape)),
        command(1,len(actors),segment_ptr(3,actor_list)),command(0x14),
    ]
    room[:len(commands)*8] = b''.join(commands)
    return room,extra_collision,models


def build_scene(original, room_address, faces, oot_scene):
    # Preserve the original bank and its segment-2 texture addresses.
    scene = bytearray(oot_scene)
    col = Collision()
    for kind, polygon in faces:
        col.surface = kind
        if len(polygon)==3:
            col.triangles(polygon,[(0,1,2)])
        else:
            col.quad(*polygon)
    collision = new_collision(scene, col)
    camera = unpack_from('>I',scene,collision+32)[0]&0xffffff
    pack_into('>h',scene,camera,0x11)  # Native close indoor camera: CAM_SET_DUNGEON0
    # Surface 1 uses the native slick-slope motion. Surface 2 takes Link back to the coast.
    surfaces = append(scene, pack('>6I',0,0,0,0x10,0x100,0))
    pack_into('>I',scene,collision+28,segment_ptr(2,surfaces))
    room_list = append(scene, pack('>2I',*room_address))
    spawn = append(scene, pack('>H6hH',0,0,-98,1877,7,(180<<7)|127,127,0x0dff))
    spawn_map = append(scene,b'\0\0')
    _,_,old_exits = get_command(original,0,0x13)
    exits = append(scene,original[old_exits:old_exits+2],2)
    assert scene[exits:exits+2] == b'\x12\x00'
    _,n,old_lights = get_command(oot_scene,0,0x0F)
    lights = bytearray(oot_scene[old_lights:old_lights+n*22])
    for at in range(0,len(lights),22):lights[at+15:at+18]=bytes((30,7,10))
    lighting = append(scene,lights)
    commands = [
        command(6,0,segment_ptr(2,spawn_map)),command(0,1,segment_ptr(2,spawn)),
        command(3,0,segment_ptr(2,collision)),command(4,1,segment_ptr(2,room_list)),
        command(0x11,0,0x100),command(0x13,0,segment_ptr(2,exits)),command(0x1B),
        command(0x0F,n,segment_ptr(2,lighting)),command(0x15,0,0x7F),command(0x14),
    ]
    scene[:len(commands)*8] = b''.join(commands)
    return scene


def room_actor(builder, obj, models, text_id, music=None):
    code, symbols = object_text(obj)
    text_size = (160+len(code)+15)&~15
    data = bytearray(text_size)
    data[160:160+len(code)] = code
    profile = append(data,bytes(32),16)
    info = append(data,pack(f'>{len(models)+1}I',*models,text_id)+pack('>BH3B',0x0e,text_id,0x0c,0x12,0x10)+bytes(2)+pack('>2I',*(music or (0,0))),16)
    for i,name in enumerate(('init','destroy','update','draw')):
        origin = i*40
        delta = (160+symbols[name]-origin-24)//4
        pack_into('>10I',data,origin,
                  0x27BDFFE0,0xAFBF001C,0x04110001,0,0x27E60000|(info-origin-16),
                  0x04110000|(delta&0xffff),0,0x8FBF001C,0x03E00008,0x27BD0020)
    vram = 0x80C50000
    pack_into('>HBBIHHI4I',data,profile,ROOM_ACTOR,6,0,0x30,1,0,0x164,
              *(vram + i*40 for i in range(4)))
    data.extend(bytes(-len(data)%16))
    relocs = [0x82000000 | (profile-text_size+i) for i in (16,20,24,28)]
    trailer = pack('>9I',text_size,len(data)-text_size,0,0,4,*relocs)
    trailer += bytes(-(len(trailer)+4)%16)
    data.extend(trailer+pack('>I',len(trailer)+4))
    slot,vrom = add_dma(builder,data)
    entry = 0x109B20+ROOM_ACTOR*32
    assert builder.code[entry:entry+32] == bytes(32)
    pack_into('>8I',builder.code,entry,*vrom,vram,vram+len(data),0,vram+profile,0,0)
    return slot


def lower_jabu(builder):
    rom = builder.r
    original_room = rom.entries[COAST_ROOM][:2]
    room = bytearray(rom.read(COAST_ROOM))
    moved = set()
    for _,op,count,ptr in headers(room):
        if op != 1:
            continue
        for offset in range(ptr&0xffffff,(ptr&0xffffff)+count*16,16):
            if unpack_from('>H',room,offset)[0] == JABU_ACTOR and offset not in moved:
                assert unpack_from('>3h',room,offset+2) == (-520,-225,520)
                pack_into('>h',room,offset+4,-225+JABU_DROP)
                moved.add(offset)
    assert len(moved) == 3

    coast = bytearray(rom.read(COAST_SCENE))
    collision_headers = {p&0xffffff for _,op,_,p in headers(coast,2) if op==3}
    for ptr in collision_headers:
        count,vertices,polygons,poly_addr = unpack_from('>H2xIH2xI',coast,ptr+12)
        assert count==1079 and polygons==1477
        vb,pb = vertices&0xffffff,poly_addr&0xffffff
        indices = range(923,997)  # Test 69's collision block, before the later UFO addition.
        for i in indices:
            off = vb + i*6+2
            y = unpack_from('>h',coast,off)[0]
            pack_into('>h',coast,off,y+JABU_DROP)
        changed = 0
        for i in range(polygons):
            off = pb+i*16
            _,a,b,c,_,ny,_,distance = unpack_from('>4H4h',coast,off)
            hits = sum((val&0x1fff) in indices for val in (a,b,c))
            if hits:
                assert hits==3
                pack_into('>h',coast,off+14,distance-round(ny*JABU_DROP/32767))
                changed += 1
        assert changed==133

    spawns = {ptr&0xffffff for _,op,n,ptr in headers(coast,2) if op==0 and n>=15}
    for array in spawns:
        off = array+14*16
        assert unpack_from('>3h',coast,off+2) == (-520,-95,708)
        pack_into('>3h',coast,off+2,-520,-316,618)
    assert spawns

    vrom = builder.place(COAST_ROOM,room)
    for _,op,count,p in headers(coast,2):
        if op==4:
            for i in range(count):
                off = (p&0xffffff)+i*8
                if unpack_from('>2I',coast,off)==original_room:
                    pack_into('>2I',coast,off,*vrom)
    write_scene(builder,COAST,builder.place(COAST_SCENE,coast))

    overlay = bytearray(rom.read(JABU_OVERLAY))
    for off,old,new in ((0xB8,0x294CFEB3,-446),(0x12C,0x294CFF12,-326),
                        (0x138,0x294CFF6D,-248),(0x150,0x296C0240,550)):
        assert unpack_from('>I',overlay,off)[0] == old
        pack_into('>I',overlay,off,(old&0xffff0000)|(new&0xffff))
    builder.place(JABU_OVERLAY,overlay,grow=False,compress=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base','props','actor','clean','prior','output'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--oot',type=Path,required=True)
    args = parser.parse_args()
    base,prior = args.base.read_bytes(),args.prior.read_bytes()
    clean = romio.canonical_rom(args.clean.read_bytes())
    assert sha256(base).hexdigest()==PROJECT and sha256(clean).hexdigest()==CLEAN
    assert romio.apply_bps(clean,prior)==base
    builder = Builder(base)
    oot_scene,oot_room = read_original(args.oot)
    room,faces,models = build_room(json.loads(args.props.read_text()),oot_room,builder.r.read(STOMACH_ROOM),builder.r.read(STOMACH_SCENE))
    faces = collision(oot_scene)+faces
    room_address = builder.place(STOMACH_ROOM,room)
    scene = build_scene(builder.r.read(STOMACH_SCENE),room_address,faces,oot_scene)
    write_scene(builder,STOMACH,builder.place(STOMACH_SCENE,scene))
    text_id, bank = install_dialogue(builder)
    room_actor(builder,args.actor,models,text_id)
    lower_jabu(builder)
    write_core_and_bank(builder,bank)
    romio.repair_checksum(builder.r.data)
    result = bytes(builder.r.data)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'test.z64').write_bytes(result)
    (args.output/'Jabu-Jabus-Magen-PAL11.bps').write_bytes(cumulative_patch(clean,prior,base,result))
    print('Room bytes',len(room),'sha256',sha256(result).hexdigest())


if __name__ == '__main__':
    main()
