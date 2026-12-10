"""Read the supplied PAL OoT Boomerang room and adapt its native display lists."""
from hashlib import sha256
from math import cos, pi, sin
from struct import pack, pack_into, unpack_from
import zipfile

from build_native import append, command, get_command, romio, segment_ptr
from helpers import batches, tri_bits

SCALE = .7
FRAMES = 16


def point(x, y, z):
    lift = max(0, min(1,(1260-x)/200))*58
    return round((z+4685)*SCALE), round(-320+(y+340)*SCALE+lift), round(180-(x-1060)*SCALE)


def matrix_product(left, right):
    return [[sum(left[i][k]*right[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def read_matrix(data, at):
    high = unpack_from('>16h', data, at)
    low = unpack_from('>16H', data, at+32)
    values = [hi+lo/65536 for hi,lo in zip(high,low)]
    return [values[i:i+4] for i in range(0,16,4)]


def write_matrix(matrix):
    fixed = [round(value*65536) for row in matrix for value in row]
    return pack('>16H16H', *((value>>16)&65535 for value in fixed), *(value&65535 for value in fixed))


def read_original(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            names = [name for name in archive.namelist() if name.lower().endswith(('.z64','.n64','.v64'))]
            assert len(names)==1
            rom = romio.canonical_rom(archive.read(names[0]))
    else:
        rom = romio.canonical_rom(path.read_bytes())
    # PAL 1.0, as supplied in this session.
    assert rom[0x3e:0x40]==b'P\0' and rom[0x10:0x18].hex()=='b044b569373c1985'

    def file(slot):
        start,end,physical,compressed = unpack_from('>4I', rom,0x7950+slot*16)
        raw = rom[physical:compressed or physical+end-start]
        result = romio.decode_yaz0(raw) if compressed else raw
        assert len(result)==end-start
        return bytearray(result)
    scene,room = file(1203),file(1213)
    _, count, actors = get_command(room,0,1)
    actor_ids = [unpack_from('>H',room,actors+i*16)[0] for i in range(count)]
    assert actor_ids == [0x3a]*4+[0x0a]
    print('OoT source',sha256(rom).hexdigest(),'room 9',len(room),'bytes')
    return scene,room


def collision(scene):
    _,_,header = get_command(scene,0,3)
    vc,vp,pc,pp = unpack_from('>H2xIH2xI',scene,header+12)
    vertices = [unpack_from('>3h',scene,(vp&0xffffff)+i*6) for i in range(vc)]
    faces = []
    for i in range(pc):
        polygon = unpack_from('>4H4h',scene,(pp&0xffffff)+i*16)
        corners = [vertices[j&8191] for j in polygon[1:4]]
        # The source scene closes this doorway while its neighbouring room is absent.
        if all(v[0]==1070 for v in corners):
            continue
        if all(1060<=v[0]<=1940 and -5065<=v[2]<=-4305 for v in corners):
            transformed = [point(*v) for v in corners]
            if all(v[1]==-340 and v[0]<=1260 for v in corners):
                for left,right,kind in ((-1000,-14,0),(-14,14,1),(14,1000,0)):
                    clipped = transformed
                    for boundary,direction in ((left,1),(right,-1)):
                        output = []
                        for a,b in zip(clipped,clipped[1:]+clipped[:1]):
                            inside = (a[0]-boundary)*direction>=0
                            other_inside = (b[0]-boundary)*direction>=0
                            if inside:
                                output.append(a)
                            if inside!=other_inside:
                                t = (boundary-a[0])/(b[0]-a[0])
                                output.append(tuple(round(a[j]+(b[j]-a[j])*t) for j in range(3)))
                        clipped = output
                    for j in range(1,len(clipped)-1):
                        triangle = [clipped[0],clipped[j],clipped[j+1]]
                        if len(set(triangle))==3:
                            faces.append((kind,triangle))
            else:
                faces.append((0,transformed))
    assert len(faces)==86
    return faces


def adapt_display(room, post=None, center=(0,-320,0)):
    _,_,shape = get_command(room,0,0x0a)
    entries = unpack_from('>I',room,shape+4)[0]&0xffffff
    root,transparent = unpack_from('>2I',room,entries)
    assert root==0x030037d0 and transparent==0
    transform = [
        [0,0,-SCALE,0], [0,SCALE,0,0], [SCALE,0,0,0],
        [4685*SCALE,-320+340*SCALE,180+1060*SCALE,1],
    ]
    if post is not None:
        transform = matrix_product(transform,post)
    baseline = segment_ptr(3,append(room,write_matrix(transform),16))
    matrices = set()
    commands = set()
    static_vertices = set()
    base_matrix = True

    def walk(pointer):
        nonlocal base_matrix
        assert pointer>>24==3
        at = pointer&0xffffff
        while at not in commands:
            commands.add(at)
            first,second = unpack_from('>2I',room,at)
            opcode = first>>24
            if opcode==0xda and second>>24==3:
                matrices.add(second&0xffffff)
                base_matrix = False
            if opcode==0xda and second==0x800fcd00:
                pack_into('>I',room,at+4,baseline)
                base_matrix = True
            if opcode==1 and base_matrix:
                count = (first>>12)&255
                assert second>>24==3
                static_vertices.update(range(second&0xffffff,(second&0xffffff)+count*16,16))
            if opcode==0xde:
                walk(second)
            if opcode==0xdf or opcode==0xde and first&0x10000:
                break
            at += 8
    walk(root)
    for at in static_vertices:
        x,y,_ = unpack_from('>3h',room,at)
        lift = max(0,min(1,(1260-x)/200))*58/SCALE
        pack_into('>h',room,at+2,round(y+lift))
    for at in matrices:
        room[at:at+64] = write_matrix(matrix_product(read_matrix(room,at),transform))

    animation = []
    for frame in range(FRAMES):
        sx=1+.006*cos(2*pi*frame/FRAMES); sy=1+.018*sin(2*pi*frame/FRAMES)
        pulse = [[sx,0,0,0],[0,sy,0,0],[0,0,sx,0],[center[0]*(1-sx),center[1]*(1-sy),center[2]*(1-sx),1]]
        pulse_address = segment_ptr(3,append(room,write_matrix(pulse),16))
        addresses = sorted(commands)
        copied_at = append(room,bytes(len(addresses)*8),8)
        copied = {address:copied_at+i*8 for i,address in enumerate(addresses)}
        for address in addresses:
            first,second = unpack_from('>2I',room,address)
            if first>>24==0xde:
                second = segment_ptr(3,copied[second&0xffffff])
            if first>>24==0xda and second==0x0d000000:
                second = pulse_address
            pack_into('>2I',room,copied[address],first,second)
        calls = [
            (0xda380003,baseline),
            (0xfb000000,0x80808080),
            (0xde000000,segment_ptr(3,copied[root&0xffffff])),
            (0xdf000000,0),
        ]
        animation.append(segment_ptr(3,append(room,b''.join(pack('>2I',*c) for c in calls),8)))
    return animation


def throat(room):
    """Join a short descent to the original passage, using its original material."""
    # First ring matches every corner of the original mouth opening at z=430.
    sections = ((430,-200,60),(336,-220,56),(267,-226,56),(220,-245,56),(180,-262,56))
    faces,collisions = [],[]

    def quad(vertices,kind=0):
        collisions.append((kind,[v[:3] for v in vertices]))
        faces.extend([vertices[i] for i in triangle] for triangle in ((0,1,2),(0,2,3)))

    def vertex(x,y,z,shade,u,v):
        return (round(x),round(y),round(z),0,round(u),round(v),shade,shade,shade,255)

    for index,(outer,inner) in enumerate(zip(sections,sections[1:])):
        z,y,w = outer
        iz,iy,iw = inner
        for lo,hi in ((-w,-14),(-14,14),(14,w)):
            kind = int(index>=1 and lo==-14)
            quad([vertex(lo,y,z,199,lo*7,z*7),vertex(hi,y,z,199,hi*7,z*7),
                  vertex(hi,iy,iz,203,hi*7,iz*7),vertex(lo,iy,iz,203,lo*7,iz*7)],kind)
        def ring(z,y,w):
            if z==430:
                return [(-60,y,z),(-80,y+20,z),(-80,y+120,z),(-40,y+160,z),(40,y+160,z),(80,y+120,z),(80,y+20,z),(60,y,z)]
            profile=((-1,0),(-1,.50),(-.7,.83),(-.25,1),(.25,1),(.7,.83),(1,.50),(1,0))
            return [(x*w,y+h*112,z)for x,h in profile]
        outer_ring,inner_ring=ring(z,y,w),ring(iz,iy,iw)
        for j in range(7):
            a,b=outer_ring[j],outer_ring[j+1];c,d=inner_ring[j],inner_ring[j+1]
            quad([vertex(*a,174,z*8,j*160),vertex(*c,174,iz*8,j*160),vertex(*d,200,iz*8,(j+1)*160),vertex(*b,200,z*8,(j+1)*160)])
    # Copy the room's CI8 material setup, retaining both original texture pointers.
    calls = [(0xda380003,0)]
    identity = [[int(i==j) for j in range(4)] for i in range(4)]
    calls[0] = (0xda380003,segment_ptr(3,append(room,write_matrix(identity),16)))
    calls += [unpack_from('>2I',room,at) for at in range(0x6e0,0x790,8)]
    calls.append((0xd9fdffff,0))  # Vertex colors on the added passage.
    for vertices,triangles in batches(faces):
        address = segment_ptr(3,append(room,b''.join(pack('>3hH2h4B',*v) for v in vertices),16))
        calls.append((0x01000000|(len(vertices)<<12)|(len(vertices)<<1),address))
        for i in range(0,len(triangles),2):
            first = tri_bits(*triangles[i])
            calls.append((0x06000000|first,tri_bits(*triangles[i+1])) if i+1<len(triangles)
                         else (0x05000000|first,0))
    calls.append((0xdf000000,0))
    return segment_ptr(3,append(room,b''.join(pack('>2I',*call) for call in calls),8)),collisions
