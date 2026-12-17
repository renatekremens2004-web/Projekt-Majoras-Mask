"""F3DEX2 geometry for the black canyon. See README for the eye's attribution."""
from hashlib import sha256
import json
import math
import random
from struct import pack, unpack_from
import numpy as np
from build_native import append, batches, tri_bits, wrap_dl, Collision

EYE_SHA = '369c000edc7a12a3426c10e12ab6cee55ab1568607dcb6e77c6850521aecbd8d'
# Vertex color * primitive color. Iris only, so neither the sclera nor
# the glint changes tint as we switch between instances of the shared mesh.
IRIS = dict(blue=0x47ADF6FF, amber=0xFFAA28FF, green=0x38DF8CFF,
            violet=0xC076FFFF, ice=0xC9E9F1FF)
SHADE = (0xFCFFFFFF, 0xFFFE7838)
TEX_SHADE = (0xFC127FFF, 0xFFFFF838)
PRIM_SHADE = (0xFC327FFF, 0xFFFFF838)
SYNC = (0xE7000000, 0)
OPA = [SYNC, (0xE3000A01, 0x00100000), (0xE200001C, 0xC8112078),
       (0xD9C0F9FF, 0x00210005), (0xF8000000, 0x000000FF)]


def emit_mesh(data, segment, faces):
    cmds = []
    for vertices, tris in batches(faces):
        vtx = b''.join(pack('>3hH2h4B', *v[:3], 0, *v[3:], 255) for v in vertices)
        n = len(vertices)
        cmds.append((0x01000000 | n << 12 | n << 1, segment | append(data, vtx, 16)))
        for k in range(0, len(tris), 2):
            first = tri_bits(*tris[k])
            if k + 1 == len(tris):
                cmds.append((0x05000000 | first, 0))
            else:
                cmds.append((0x06000000 | first, tri_bits(*tris[k+1])))
    return cmds


def source_rings(path):
    # Low Poly Eyeball, BurritoDog, CC BY 4.0. All model coordinates are
    # read from the provided GLB. The two nested axis transforms cancel.
    raw = path.read_bytes()
    assert raw[:4] == b'glTF' and sha256(raw).hexdigest() == EYE_SHA
    n = unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20+n])
    def array(i):
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        off = n + 28 + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        if a['type'] == 'SCALAR':
            return np.frombuffer(raw, '<u4', a['count'], off)
        return np.frombuffer(raw, '<f4', a['count']*3, off).reshape(-1, 3)
    rings = {}
    for mesh in doc['meshes']:
        p = mesh['primitives'][0]
        points = array(p['attributes']['POSITION'])[array(p['indices'])]
        part = doc['materials'][p['material']]['name']
        rows = {}
        for x, y, z in points:
            key = round(float(y), 4)
            # Original visual axis is +Y. Use +Z for the tracking matrices.
            column = round(math.atan2(-float(z), float(x))*16/math.pi) % 32
            v = tuple(round(float(c)*1024) for c in (x, -z, y))
            rows.setdefault(key, {})[column if v[:2] != (0,0) else 0] = v
        rings[part] = [list(sorted(row.items())) for _,row in sorted(rows.items())]
    assert {k:len(v) for k,v in rings.items()} == dict(Eye_outside=15, Eye_inside=3, Eye_outline=2)
    return rings


def eye(data, rings, segments):
    # Two LODs, both retaining the exact iris/pupil boundary rings.
    def strip(name, row_ids):
        def shade(v, layer, k):
            x,y,z = [i/1024 for i in v]
            if name == 'Eye_inside':
                # Dark limbal ring and fine spoke shading.
                g = [38, 255, 139][layer] - (k%2)*[12, 38, 44][layer]
                rgb = (g,g,g)
            elif name == 'Eye_outline':
                rgb = (2,1,7)
            else:
                key = max(0., -.38*x+.62*y+.68*z)
                rim = max(0., -y*.82+x*.3)**2
                t = 0.21 + .79*key**.8
                rgb = (min(255, round(246*t+140*rim)), round(237*t), round(243*t+8))
            return (*v,0,0,*rgb)
        rows = []
        for j in row_ids:
            ring = rings[name][j]
            pts = [v for k,v in ring if k % (32//segments) == 0]
            assert len(pts) in (1, segments)
            rows.append([shade(pts[k%len(pts)],j,k) for k in range(segments)])
        faces = []
        for outer,inner in zip(rows,rows[1:]):
            for k in range(segments):
                a,b,c,d = outer[k-1],outer[k],inner[k],inner[k-1]
                if a[:3] != b[:3]: faces.append((a,b,c))
                if c[:3] != d[:3]: faces.append((a,c,d))
        return faces
    whites = strip('Eye_outside', [0,4,6,8,10,12,13,14] if segments==16 else [0,6,8,11,14])
    pupil = strip('Eye_outline', range(2))
    iris = strip('Eye_inside',range(3))
    # Small corneal catchlights above the pupil, in the same rotating space.
    flecks = []
    for x,y,z,r in [(-116,119,1010,58),(14,190,1012,22)]:
        pts = [(x+round(r*math.cos(k*math.pi/3)),y+round(r*math.sin(k*math.pi/3)),z,
                0,0,255,255,255) for k in range(6)]
        flecks.extend((pts[0],pts[k],pts[k+1]) for k in range(1,5))
    seg = 0x0B000000
    faces = whites + pupil + flecks
    dl = [SYNC, SHADE, *emit_mesh(data,seg,faces), SYNC, PRIM_SHADE, *emit_mesh(data,seg,iris)]
    return seg | wrap_dl(data,dl), len(faces)+len(iris)


def floor_texture(darker=False):
    tile = bytearray()
    for j in range(32):
        for i in range(32):
            edge = min(i%16, j%16, 15-i%16, 15-j%16)
            if (i//16) != (j//16):
                red = ((6, 8, 10, 11) if darker else (19, 22, 23, 24))[min(edge,3)]
                color = (red<<11) | ((0 if darker else 1)<<6) | ((1 if darker else 2)<<1) | 1
            else:
                color = 1
            tile.extend(pack('>H',color))
    return tile


def wire_texture():
    # I8 triangular distance field. A thin red core and a two-texel falloff
    # are part of the same opaque surface, eliminating coplanar wire z-fighting.
    pixels = bytearray()
    for y in range(64):
        for x in range(64):
            d = min(x,y,abs(63-x-y)/math.sqrt(2))
            pixels.append(round(205*math.exp(-2.2*d*d)+50*math.exp(-0.52*d)))
    return pixels


def surface(room, faces, wire=False, darker=False):
    offset = append(room, wire_texture() if wire else floor_texture(darker), 16)
    dl = [*OPA, (0xE3001001, 0), TEX_SHADE, (0xD7000002,0xffffffff),
          (0xFD900000 if wire else 0xFD100000, 0x03000000 | offset),
          (0xE2001E01,0), (0xF5900000 if wire else 0xF5100000,0x07000000),
          (0xE6000000,0), (0xF3000000,0x077ff100 if wire else 0x073ff100),SYNC,
          (0xF5881000,0x00080200) if wire else (0xF5101000,0x00014050),
          (0xF2000000,0x000fc0fc if wire else 0x0007c07c)]
    return wrap_dl(room,dl + emit_mesh(room,0x03000000,faces))


STEP = 420
FRONT = -6720
BACK = 4200
SPAWN = (0,0,3200)
RETURNS = (FRONT+STEP, BACK-STEP)


def canyon(room, darker=False):
    rng = random.Random(4901)
    col = Collision()
    zs = list(range(FRONT, BACK+1, STEP))
    heights = [0,300,615,1000,1430,1900,2470,3250]
    walls, floor = [], []
    def wire(a,b,c):
        # Put the longest edge along the diagonal to limit line distortion.
        p = [a,b,c]
        j = max(range(3),key=lambda j:math.dist(p[j-1],p[(j+1)%3]))
        q = p[j:]+p[:j]
        def vertex(v,u,t):
            f = max(0,1-(v[1]/3250)**1.35)
            if darker:
                glow = .66 + .34 * math.cos(v[2] * .0018)**2
                return (*v,u,t,round(177*f*glow),round(5*f),round(12*f))
            return (*v,u,t,round(255*f),round(17*f),round(22*f))
        walls.append((vertex(q[0],0,0),vertex(q[1],2016,0),vertex(q[2],0,2016)))
    def panel(a,b,c,d,collide):
        if rng.randrange(2): a,b,c,d = b,c,d,a
        for tri in [(a,b,c),(a,c,d)]:
            wire(*tri)
            if collide:
                col.triangles(tri,[(0,1,2)])
    ridges = {}
    for side in (-1,1):
        bank = []
        for i,z in enumerate(zs):
            spine = round(552+147*math.sin(.79*i+side)+62*math.cos(i*1.72))
            shift = round(95*math.sin(i*.65))
            pts = []
            for j,h in enumerate(heights):
                x = side*(spine + rng.randint(-80,85) + j*58 + rng.randint(-41,42)*j) + shift
                y = h if not j or j==len(heights)-1 else h+rng.randint(-84,100)
                k = z if not j or i in (0,len(zs)-1) else z+rng.randint(-116,116)
                pts.append((x,y,k))
            if bank:
                for j in range(len(heights)-1):
                    a,b = bank[-1][j:j+2]
                    d,c = pts[j:j+2]
                    points = (a,b,c,d) if side<0 else (d,c,b,a)
                    panel(*points,j<2)
            bank.append(pts)
        ridges[side] = bank
    for end in (0,-1):
        left,right = [ridges[s][end] for s in (-1,1)]
        prev=left
        for k in range(1,5):
            curr = [tuple(round(x+(y-x)*k/4) for x,y in zip(a,b)) for a,b in zip(left,right)]
            for j in range(len(curr)-1):
                points = (prev[j],curr[j],curr[j+1],prev[j+1])
                panel(*(points if end==0 else points[::-1]),j<2)
            prev=curr
    # World-space UVs cross each wall seam unbroken. Two exit strips at the
    # extremes of the gulf, with a continuous uninterrupted centre aisle.
    def row(i):
        a,b = [ridges[s][i][0] for s in (-1,1)]
        return [a,(a[0]//2,0,zs[i]),(0,0,zs[i]),(b[0]//2,0,zs[i]),b]
    def ground(v):
        x,y,z = v
        return (*v,round(x*512/72),round(z*512/72)-((base//144)*1024),255,255,255)
    for i,base in enumerate(zs[:-1]):
        p,q = row(i),row(i+1)
        col.surface = int(i in (0,len(zs)-2))
        col.quad(p[0],q[0],q[-1],p[-1])
        for j in range(4):
            a,b,c,d=map(ground,(p[j],q[j],q[j+1],p[j+1]))
            floor.extend(((a,b,c),(a,c,d)))
    mat = [surface(room,floor,darker=darker),surface(room,walls,True,darker)]
    dl = wrap_dl(room,[(0xDE000000,0x03000000|loc) for loc in mat]+[SYNC,(0xD7000000,0)])
    return dl, col, dict(floorTriangles=len(floor),wallTriangles=len(walls),
                         collisionPolys=len(col.polygons),length=BACK-FRONT,
                         maxHeight=heights[-1],returnZ=RETURNS,spawn=SPAWN)
