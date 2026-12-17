"""Build the extra stationary cast from assets already in the PAL hack."""
from struct import pack_into, unpack_from as u

import numpy as np
from scipy.spatial.transform import Rotation

from figures import mtx, pose
from install import append, wrap_dl


def align(source, target):
    source = source/np.linalg.norm(source)
    target = target/np.linalg.norm(target)
    axis = np.cross(source, target)
    sine = np.linalg.norm(axis)
    assert sine > 1e-8
    return Rotation.from_rotvec(axis/sine*np.arctan2(sine, source@target)).as_matrix()


def transform(rotation, old_pivot, new_pivot):
    mat = np.eye(4)
    mat[:3,:3] = rotation
    mat[:3,3] = new_pivot-rotation@old_pivot
    return mat


def horizontal_arm(palette, bones, pivots, side, original):
    direction = np.array([side, 0., 0.])
    destination = pivots[0].copy()
    for i, bone in enumerate(bones):
        origin = pivots[i]
        if i+1<len(pivots):
            step = pivots[i+1]-origin
            rotation = align(step, direction)
        palette[bone] = transform(rotation, origin, destination)@original[bone]
        if i+1<len(pivots):
            destination += direction*np.linalg.norm(step)


def costume(b, actor):
    start, end, vram, _, _, profile = u('>6I', b.code, 0x109b20+32*actor)
    slot = next(i for i, (a,z,*_) in enumerate(b.r.entries) if a<=start<end<=z)
    begin = start-b.r.entries[slot][0]
    overlay = b.r.read(slot)[begin:begin+end-start]
    stub = u('>I', overlay, profile-vram+(16 if actor==0x4e else 24))[0]-vram
    info = stub+16+u('>h', overlay, stub+18)[0]
    if actor==0x4e:
        data, dl, last, bones = u('>4I', overlay, info)
        data += info
        assert bones==17 and last==60512
    else:
        assert u('>I',overlay,info)[0]==info
        data, dl, last, bones = u('>4I', overlay, info+12)
        assert bones==13 and last==33344
    mesh = bytearray(overlay[data:data+last])
    original = [np.eye(4) for _ in range(bones)]
    palette = original.copy()
    if actor==0x4e:
        for side, chain in ((1,(5,6,7)),(-1,(8,9,10))):
            points = np.array([[6*side,59,1],[16.4*side,55,1],[21*side,43,12]])*16
            horizontal_arm(palette, chain, points, side, original)
    else:
        # The upper and lower arms are already a continuous rigid mesh
        # at the elbow. Rotate the assembled limb from its shoulder.
        for side, chain in ((1,(8,9)),(-1,(10,11,12))):
            pivot = np.array([12*side,41,0])*16
            rotation = align(np.array([12*side,-8,1]),np.array([side,0,0]))
            for bone in chain:
                palette[bone] = transform(rotation,pivot,pivot)
    return mesh, dl, palette


def visitor(b):
    obj = b.r.read(489)
    dl, poses = u('>2I',obj,0xcba0)
    assert (dl,poses)==(0x0f00eec0,0xf6c0)
    original = []
    for j in range(16):
        words = u('>16h16H',obj,poses+j*64)
        original.append(np.array([words[i]+words[i+16]/65536 for i in range(16)]).reshape(4,4).T)
    palette = original.copy()
    for side, chain in ((-1,(7,8,9,10)),(1,(13,14,15))):
        points = np.array([original[j][:3,3] for j in chain])
        horizontal_arm(palette, chain, points, side, original)
    # The published idle frame is relative to the Visitor's native root.
    # Rebase its lowest boot vertex to the canyon floor.
    mesh = bytearray(obj[:poses])
    vertices = set()
    floor = float('inf')
    cursor,bone = dl&0xffffff,0
    while True:
        w,q = u('>2I',obj,cursor)
        cursor += 8
        op = w>>24
        if op==0xdf:
            break
        if op==0xda:
            bone = (q&0xffffff)//64
        if op==1:
            for j in range((w>>12)&255):
                at = (q&0xffffff)+j*16
                vertices.add(at)
                point = u('>3h',obj,at)
                floor = min(floor,palette[bone][1]@[*point,1])
    assert -9000<floor<-3000
    for j,mat in enumerate(palette):
        palette[j] = mat.copy()
        palette[j][1,3] -= floor
    for at in vertices:
        r,g,b,alpha = u('>4B',mesh,at+12)
        pack_into('>4B',mesh,at+12,(15*r+3*g)//32,9*g//32,11*b//32,alpha)
    return mesh, dl&0xffffff, palette


def install_cast(b, bank):
    cast = bytearray(bank[384:])
    rows = append(cast,bytes(5*32),16)

    def row(j,z,base,mat,dl,eye,mouth,kind):
        pack_into('>i7I',cast,rows+j*32,z,base,mat,dl,eye,mouth,kind,0)

    def add_mesh(j,data,dl,palette,kind,scale,x,z,yaw=0):
        base = append(cast,data,16)
        matrices = append(cast,b''.join(map(mtx,palette)),16)
        world = np.diag([scale,scale,scale,1.])
        world[:3,:3] = Rotation.from_euler('y',yaw,degrees=True).as_matrix()*scale
        world[:3,3] = [x,0,z]
        at = append(cast,mtx(world),16)
        row(j,z,base,at,dl,matrices,0,kind)

    for j,actor,x,z in ((0,0x67,-143,3080),(1,0x4e,135,3080)):
        data,dl,palette = costume(b,actor)
        add_mesh(j,data,dl,palette,2,1/16,x,z)
    data,dl,palette = visitor(b)
    add_mesh(2,data,dl,palette,3,.0075,-145,2880,165)

    figures = [
        # Object, skeleton, idle, first arm, eye, mouth, X, Z
        (0xa7,0x15c28,0xa174,2,0x11ad8,0x14ad8,148,2745),  # Cremia
        (0x107,0x96e8,0xb09c,8,0x2950,0,-170,2410),  # Postman
    ]
    for j,(obj,skel,anim,arm,eye,mouth,x,z) in enumerate(figures,3):
        data,mat,cmds = pose(b,b,obj,skel,anim,arm,x,z,eye)
        base = append(cast,data,16)
        row(j,z,base,append(cast,mat,16),wrap_dl(cast,cmds),base+eye,base+mouth,0)

    pack_into('>I',cast,32+2*32+28,rows)
    pack_into('>I',cast,32+3*32+28,5)
    extra = len(cast)-len(bank)+384
    bank[384:] = cast
    return extra
