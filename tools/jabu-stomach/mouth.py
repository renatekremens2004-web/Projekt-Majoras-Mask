"""Retain the project's original inner mouth before the stomach descent."""
from struct import unpack_from, pack_into, pack
from build_native import append, get_command, segment_ptr

SHIFT_Z, SHIFT_Y = 1557, 120


def restore(room, original_room, original_scene):
    offset = append(room,original_room,16)
    visited, vertices = set(),set()
    copied_textures = {}
    def texture(pointer):
        if pointer not in copied_textures:
            start=pointer&0xffffff;size=512 if start in (0x139d0,0x13bd8) else 4096
            raw=bytearray(original_scene[start:start+size]);assert len(raw)==size
            # Keep teeth/neutral highlights; make flesh a slightly darker wine red.
            if size==512:
                for j in range(0,size,2):
                    value=unpack_from('>H',raw,j)[0];r,g,b=(value>>11)&31,(value>>6)&31,(value>>1)&31
                    if r>=6 and r>g*1.08 and r>b*1.05:
                        g=round(g*.80);b=min(31,round(b*1.10));pack_into('>H',raw,j,(r<<11)|(g<<6)|(b<<1)|(value&1))
            copied_textures[pointer]=segment_ptr(3,append(room,raw,16))
        return copied_textures[pointer]

    def walk(pointer):
        at = pointer&0xffffff
        while at not in visited:
            visited.add(at)
            first,second = unpack_from('>2I',original_room,at)
            op = first>>24
            if op==1:
                count = (first>>12)&255
                vertices.update(range(second&0xffffff,(second&0xffffff)+count*16,16))
            if op==0xde:
                walk(second)
            if op==0xfd and second>>24==2:
                pack_into('>I',room,offset+at+4,texture(second))
            if op in (1,0xfd,0xde,0xda) and second>>24==3:
                pack_into('>I',room,offset+at+4,second+offset)
            if op==0xdf or op==0xde and first&0x10000:
                break
            at += 8
    for root in (0x03002cd8,0x03004060):
        walk(root)
    for at in vertices:
        x,y,z = unpack_from('>3h',original_room,at)
        pack_into('>3h',room,offset+at,x,y+SHIFT_Y,z+SHIFT_Z)
        if z==-1127 and original_room[at+15]==255:
            room[offset+at+12:offset+at+15]=bytes((174,174,174))  # Keep the new opening lit instead of the old black end fade.
    root = append(room,pack('>6I',0xde000000,0x03002cd8+offset,0xde000000,0x03004060+offset,0xdf000000,0),8)

    _,_,header = get_command(original_scene,0,3)
    vc,vp,pc,pp = unpack_from('>H2xIH2xI',original_scene,header+12)
    vs = [unpack_from('>3h',original_scene,(vp&0xffffff)+i*6) for i in range(vc)]
    faces = []
    for i in range(pc):
        poly = unpack_from('>4H4h',original_scene,(pp&0xffffff)+i*16)
        points = [vs[j&8191] for j in poly[1:4]]
        if all(v[2]>=-1127 for v in points) and not all(v[2]==-1127 for v in points):
            kind = 2 if all(v[2]>=336 for v in points) and poly[5]>0 else 0
            faces.append((kind,[(x,y+SHIFT_Y,z+SHIFT_Z) for x,y,z in points]))
    assert faces
    return segment_ptr(3,root),faces
