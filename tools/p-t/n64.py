"""Pack two independent static F3DEX2 models for segment 0x0B. No ROM required."""
from pathlib import Path
from collections import defaultdict
from struct import pack, unpack_from
import math
import sys
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/joko-klaas'))
from helpers import batches, tri_bits

ASSETS = ROOT/'assets/P-T-Modellprobe'
OUT = ASSETS/'N64'
OUT.mkdir(exist_ok=True)
BASE = 0x0B000000
SCALE = 65*16/1.90  # Joko = 65 world units in the existing actor at 1/16.
OFFSETS = {'P': -.61, 'T': .40}
HEIGHTS = {'P': 1.08, 'T': 2.06}


def read_obj():
    pos, uv, normals = [], [], []
    groups = {name: defaultdict(list) for name in OFFSETS}
    for line in (ASSETS/'P-und-T.obj').read_text().splitlines():
        p = line.split()
        if not p:
            continue
        if p[0] == 'o':
            name = p[1]
        elif p[0] == 'v':
            x,y,z = map(float,p[1:4])
            pos.append(((x-OFFSETS[name])*SCALE,y*SCALE,z*SCALE))
        elif p[0] == 'vt':
            u,v = map(float,p[1:3])
            uv.append((max(0,min(1,u)),max(0,min(1,1-v))))
        elif p[0] == 'vn':
            normals.append(tuple(map(float,p[1:])))
        elif p[0] == 'usemtl':
            mat = p[1]
        elif p[0] == 'f':
            assert len(p)==4
            corners = []
            for token in p[1:]:
                v,t,n = (int(k)-1 for k in token.split('/'))
                corners.append(uv[t]+pos[v]+normals[n])
            groups[name][mat].append(corners)
    assert len(pos)==754
    return groups


def clip(poly,axis,bound,sign):
    result = []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        inside = sign*(a[axis]-bound)>=0
        if inside:
            result.append(a)
        if inside != (sign*(b[axis]-bound)>=0):
            t = (bound-a[axis])/(b[axis]-a[axis])
            result.append(tuple(c+t*(d-c) for c,d in zip(a,b)))
    return result


def vertex(v,w,h,left,top):
    s,t,x,y,z,nx,ny,nz = v
    scale = 127/max(1e-8,math.hypot(nx,ny,nz))
    return (round(x),round(y),round(z),0,round((s*w-left)*32),round((t*h-top)*32),
            round(nx*scale),round(ny*scale),round(nz*scale),255)


def cut_tiles(polys,w,h,left,top):
    triangles = []
    for poly in polys:
        # Assign a face lying exactly on a tile edge to the higher tile only.
        if left+32 < w and min(p[0] for p in poly)>=(left+32)/w:
            continue
        if top+32 < h and min(p[1] for p in poly)>=(top+32)/h:
            continue
        for axis,bound,sign in ((0,left/w,1),(0,(left+32)/w,-1),(1,top/h,1),(1,(top+32)/h,-1)):
            poly = clip(poly,axis,bound,sign)
        points = [vertex(v,w,h,left,top) for v in poly]
        for j in range(1,len(points)-1):
            tri = (points[0],points[j],points[j+1])
            if len({v[:3] for v in tri})==3:
                triangles.append(tri)
    return triangles


def encode(name,groups):
    blob = bytearray()
    commands = []
    textures = 0
    count = 0
    def add(data):
        blob.extend(bytes(-len(blob)%16))
        ptr = BASE+len(blob)
        blob.extend(data)
        return ptr
    assert sum(map(len,groups.values())) == 712
    for mat,polys in groups.items():
        with Image.open(ASSETS/(mat+'.png')) as image:
            w,h = image.size
            pixels = image.convert('RGB').load()
        for top in range(0,h,32):
            for left in range(0,w,32):
                triangles = cut_tiles(polys,w,h,left,top)
                if not triangles:
                    continue
                count += len(triangles)
                data = bytearray()
                for y in range(32):
                    for x in range(32):
                        r,g,b = pixels[min(w-1,left+x),min(h-1,top+y)]
                        data.extend(pack('>H',((r>>3)<<11)|((g>>3)<<6)|((b>>3)<<1)|1))
                addr = add(data)
                textures += 1
                # Same opaque, lit RGBA16 pipeline as tools/joko-klaas/build.py.
                commands.extend([
                    (0xe7000000,0),(0xe3001001,0),(0xd9f9c9ff,0),(0xd9ffffff,0x20000),
                    (0xfa000000,0xffffffff),(0xfb000000,0xffffffff),(0xfc127fff,0xfffff239),
                    (0xd7000002,0xffffffff),(0xfd100000,addr),(0xe2001e01,0),
                    (0xf5100000,0x07094250),(0xe6000000,0),(0xf3000000,0x073ff100),
                    (0xe7000000,0),(0xf5101000,0x00094250),(0xf2000000,0x0007c07c)])
                for verts,tris in batches(triangles):
                    ptr = add(b''.join(pack('>3hH2h3bB',*v) for v in verts))
                    commands.append((0x01000000|(len(verts)<<12)|(len(verts)<<1),ptr))
                    for j in range(0,len(tris),2):
                        if j+1<len(tris):
                            commands.append((0x06000000|tri_bits(*tris[j]),tri_bits(*tris[j+1])))
                        else:
                            commands.append((0x05000000|tri_bits(*tris[j]),0))
    commands.append((0xdf000000,0))
    dl = add(b''.join(pack('>2I',*c) for c in commands))
    info = dict(address=hex(dl), size=len(blob), triangles=count, tiles=textures,
                height=round(SCALE*HEIGHTS[name])/16, actor_scale=1/16)
    validate(name,blob,info)
    (OUT/(name+'.bin')).write_bytes(blob)
    return info


def validate(name,blob,info):
    start = int(info['address'],16)-BASE
    assert start%16==0 and len(blob)==info['size']
    tiles = tris = n = 0
    ys = []
    for cursor in range(start,len(blob),8):
        a,b = unpack_from('>2I',blob,cursor)
        op = a>>24
        if op == 0xfd:
            assert (b%16==0 and BASE<=b<=BASE+start-2048)
            tiles += 1
            n = 0
        elif op == 1:
            n = (a>>12)&255
            assert 0<n<=32 and (a&255)==n*2
            assert b%16==0 and BASE<=b<=BASE+start-16*n
            for i in range(n):
                x,y,z,_,s,t = unpack_from('>3hH2h',blob,b-BASE+16*i)
                assert 0<=s<=1024 and 0<=t<=1024
                ys.append(y)
        elif op in (5,6):
            for word in ([a,b] if op==6 else [a]):
                for shift in (16,8,0):
                    k = (word>>shift)&255
                    assert k%2==0 and k//2<n
                tris += 1
        elif op==0xdf:
            assert cursor+8==len(blob)
    assert min(ys)==0 and max(ys)==round(SCALE*HEIGHTS[name])
    assert op==0xdf and tris==info['triangles'] and tiles==info['tiles']


if __name__ == '__main__':
    models = {n:encode(n,g) for n,g in read_obj().items()}
    (OUT/'modelle.json').write_text(json.dumps(models,indent=2)+'\n')
    print(models)
