"""Convert the supplied 3DS Raab mesh and color textures to the room's N64 format."""
import argparse
import json
from math import cos, radians, sin
from pathlib import Path
from struct import iter_unpack, unpack_from

from PIL import Image
from texture2ddecoder import decode_etc1


def read_mesh(path):
    data = path.read_bytes()
    assert data[:16].hex() == '29de6cc0baa4532b25f5b7a5f666e2ee'
    assert unpack_from('<I', data, 32)[0] == 7
    section_table, section_count = unpack_from('<2I', data, 44)
    sections = [unpack_from('<11I', data, 32+section_table+i*44) for i in range(section_count)]
    assert all(section[0] == 0 for section in sections)
    start, relocation, count = (sections[0][i] for i in (1,7,8))
    links = {at: sections[section][1]+offset for at,section,offset
             in iter_unpack('<III', data[relocation:relocation+count*12])}

    def ref(address):
        return links[address-start]

    def word(address):
        return unpack_from('<I', data, address)[0]

    def name(address):
        return data[address:data.index(0,address)].decode('ascii')

    for i in range(word(start+52)):
        mesh = ref(ref(start+56)+i*4)
        label = name(ref(mesh))
        vertices = ref(mesh+4)
        vertex_format = sections[6][1]
        vertex_type = ref(vertices)
        assert vertex_type in (vertex_format, vertex_format+192)
        skinned = vertex_type == vertex_format
        stride = 40 if skinned else 32
        at = ref(vertices+8)
        mesh_vertices = []
        for j in range(word(vertices+4)):
            p = at+j*stride
            xyz = unpack_from('<3f', data,p)
            normal = unpack_from('<3f',data,p+stride-20)
            uv = unpack_from('<2f', data,p+stride-8)
            mesh_vertices.append((xyz,normal,uv))
        topology = ref(mesh+16)
        triangle_count = word(topology+16)//3
        indices_at = ref(topology+20)
        triangles = list(iter_unpack('<3H', data[indices_at:indices_at+triangle_count*6]))
        assert max(max(triangle) for triangle in triangles)<len(mesh_vertices)
        groups = ref(topology+4)
        materials = ref(mesh+24)
        for j in range(word(topology)):
            group,first,last = unpack_from('<3I',data,groups+12*j)
            material = name(ref(ref(materials+group*4)))
            yield label,material,mesh_vertices,triangles[first:first+last]


def read_texture(path):
    data = path.read_bytes()
    assert data[:4] == b'\x0b\xad\xf0\x0d'
    width,height = unpack_from('<2I',data,24)
    assert width == height == 256 and unpack_from('<I',data,64)[0] == width*height//2
    # CTR ETC1 stores each group of four little-endian blocks in an 8x8 tile.
    blocks = width//4
    linear = bytearray()
    for y in range(blocks):
        for x in range(blocks):
            index = ((y//2)*(blocks//2)+x//2)*4+x%2+2*(y%2)
            offset = 84+index*8
            linear.extend(data[offset:offset+8][::-1])
    pixels = decode_etc1(bytes(linear), width, height)
    return Image.frombytes('RGBA',(width,height),pixels,'raw','BGRA')


def lowered_arm(x,y,nx,ny):
    # Bring the supplied bind-pose arms down without splitting their sleeve seams.
    reach = abs(x)
    weight = min(1, max(0, (reach-1.6)/1.65))
    weight = weight*weight*(3-2*weight)
    side = 1 if x > 0 else -1
    angle = radians(43)*weight
    c, s = cos(angle), sin(angle)
    dx, dy = reach-1.78, y-10.95
    return side*(1.78+c*dx+s*dy), 10.95-s*dx+c*dy, c*nx+s*ny*side, c*ny-s*nx*side


def convert(mesh,textures):
    atlases = {part: read_texture(textures/f'{part}_diff.a2') for part in ('Head','Body')}
    materials = {}
    faces = []
    floor = -.02
    scale = 68/(17.5-floor)
    for label,material,vertices,triangles in read_mesh(mesh):
        atlas = atlases['Body' if label=='geoBodyShape' else 'Head']
        uvs = [vertices[index][2] for face in triangles for index in face]
        u,v = zip(*uvs)
        left = max(0,int(min(u)*256)-2)
        right = min(256,int(max(u)*256)+3)
        top = max(0,int((1-max(v))*256)-2)
        bottom = min(256,int((1-min(v))*256)+3)
        cropped=atlas.crop((left,top,right,bottom)).resize((32,32),Image.Resampling.LANCZOS)
        key = f'{label}_{material}'
        materials[key] = [cropped.tobytes().hex(), [255]*3]
        for face in triangles:
            corners = []
            for index in face:
                (x,y,z),(nx,ny,nz),(u,v) = vertices[index]
                if label == 'geoBodyShape':
                    x,y,nx,ny = lowered_arm(x,y,nx,ny)
                shade = max(141,min(249, round(215+15*ny-24*nz-13*nx)))
                s = round((u*256-left)*992/(right-left))
                t = round(((1-v)*256-top)*992/(bottom-top))
                corners.append([-round(x*scale),round((y-floor)*scale),-round(z*scale),s,t,*([shade]*3)])
            faces.append((key,corners))
    return {'materials': materials, 'faces': faces}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh',type=Path)
    parser.add_argument('props',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    props = json.loads(args.props.read_text())
    props['raab'] = convert(args.mesh,args.mesh.parent/'Textures')
    args.output.write_text(json.dumps(props,separators=(',',':')))
    print('Original Stefan Raab:',len(props['raab']['faces']),'triangles')


if __name__ == '__main__':
    main()
