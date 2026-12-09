"""Decode the supplied PS2 UPL1 mesh and its TIM2 color atlas."""
from pathlib import Path
from struct import unpack_from
import argparse
from PIL import Image


def texture(path):
    data=path.read_bytes()
    assert data[:4]==b'TIM2'
    total,palette_size,image_size=unpack_from('<3I',data,16)
    header_size=unpack_from('<H',data,28)[0]
    width,height=unpack_from('<2H',data,36)
    assert image_size==width*height and palette_size==1024
    start=16+header_size
    palette=[data[start+image_size+i*4:start+image_size+i*4+4] for i in range(256)]
    pixels=bytearray()
    for index in data[start:start+image_size]:
        index=(index&~24)|((index&8)<<1)|((index&16)>>1)
        color=palette[index]
        pixels.extend((*color[:3],min(255,color[3]*2)))
    return Image.frombytes('RGBA',(width,height),pixels)


def skin_palettes(data):
    # The body batches address this shared source bone palette table.
    at=0x5b224
    count=unpack_from('<I',data,at)[0];at+=4
    palettes=[]
    for _ in range(count):
        n=unpack_from('<I',data,at)[0];at+=4
        palettes.append(unpack_from('<'+str(n)+'I',data,at));at+=n*4
    assert at==0x5b6e8
    at=0x5b6f4
    n=unpack_from('<I',data,at)[0];at+=4
    names=[]
    for _ in range(n):
        end=data.index(0,at);names.append(data[at:end].decode());at=end+1+36+10
    def target(name):
        if 'Thigh' in name:return 9 if ' L ' in name else 12
        if 'Calf' in name:return 10 if ' L ' in name else 13
        if 'Foot' in name or 'Toe' in name:return 11 if ' L ' in name else 14
        if 'UpperArm' in name:return 3 if ' L ' in name else 5
        if any(x in name for x in ('Forearm','Hand','Finger')):return 4 if ' L ' in name else 6
        if any(x in name for x in ('Head','Neck','morph')):return 7
        if 'Spine' in name or 'Clavicle' in name:return 2
        return 8
    return [[target(names[i])-2 for i in palette] for palette in palettes]


def mesh(data,positions_at,normals_at,batches_at,count,palettes=None):
    count_vertices=unpack_from('<I',data,positions_at)[0]
    vertices=[unpack_from('<3f',data,positions_at+4+i*12) for i in range(count_vertices)]
    count_normals=unpack_from('<I',data,normals_at)[0]
    normals=[unpack_from('<3f',data,normals_at+4+i*12) for i in range(count_normals)]
    triangles=[]
    at=batches_at
    for _ in range(count):
        flags,stride,material,_,group,expected,n=unpack_from('<7I',data,at)
        strip=[]
        actual=0
        for i in range(n):
            pos,normal,control=unpack_from('<3I',data,at+52+i*stride)
            u,v=unpack_from('<2f',data,at+52+(i+1)*stride-8)
            assert pos<len(vertices) and normal<len(normals)
            weights=[0.]*20
            if palettes is None:weights[5]=1.
            else:
                joints=palettes[group]
                values=unpack_from('<'+str(len(joints))+'f',data,at+52+i*stride+12) if len(joints)>1 else (1.,)
                assert stride==20+(4*len(joints) if len(joints)>1 else 0)
                for joint,weight in zip(joints,values):weights[joint]+=weight
                assert abs(sum(weights)-1)<1e-4
            strip.append((vertices[pos],normals[normal],(u,1+v),weights))
            if i>=2 and not control&0x8000:
                face=[strip[i-2],strip[i-1],strip[i]]
                if i%2:face[0],face[1]=face[1],face[0]
                triangles.append(face)
                actual+=1
        assert actual==expected,(at,actual,expected)
        at+=52+n*stride
    return triangles


def convert(path,output):
    data=path.read_bytes()
    assert data[:4]==b'UPL1' and len(data)==377717
    faces=mesh(data,0x5e,0x1a5a,0x31e46,7)
    head=faces
    body=mesh(data,0x389c3,0x3cb07,0x414d7,111,skin_palettes(data))
    faces=head+body
    output.mkdir(parents=True,exist_ok=True)
    (output/'kogoro.mtl').write_text('newmtl Kogoro\nKd 1 1 1\nmap_Kd kogoro.png\n')
    lines=['mtllib kogoro.mtl','usemtl Kogoro']
    for face in faces:
        for xyz,normal,uv,weights in face:
            lines.append('v '+' '.join(str(v) for v in xyz))
            lines.append('vn '+' '.join(str(v) for v in normal))
            lines.append('vt '+str(uv[0])+' '+str(1-uv[1]))
    for i in range(len(faces)):
        if i in (0,len(head)):lines.append('o '+('Head' if i==0 else 'Body'))
        indices=range(i*3+1,i*3+4)
        lines.append('f '+' '.join(f'{j}/{j}/{j}' for j in indices))
    (output/'kogoro.obj').write_text('\n'.join(lines)+'\n')
    texture(path.parent/'102_t01.tm2').save(output/'kogoro.png')
    print(len(faces),'original triangles')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('model',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    convert(args.model,args.output)
