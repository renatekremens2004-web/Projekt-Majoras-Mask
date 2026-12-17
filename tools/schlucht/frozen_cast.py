"""Build the extra stationary cast from assets already in the PAL hack."""
from pathlib import Path
from struct import pack_into, unpack_from as u
import subprocess

import numpy as np
from scipy.spatial.transform import Rotation

from figures import mtx, pose
from dynos_pose import frames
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


def align_chain(palette, bones, pivots, direction, original, neutral_end=False):
    """Align the upper and lower joints without scaling either limb."""
    destination = pivots[0].astype(float)
    for i, bone in enumerate(bones):
        origin = pivots[i]
        if i+1<len(pivots):
            step = pivots[i+1]-origin
            rotation = align(step, direction)
        elif neutral_end:
            rotation = np.eye(3)
        palette[bone] = transform(rotation, origin, destination)@original[bone]
        if i+1<len(pivots):
            destination += direction*np.linalg.norm(step)


def costume_floor(mesh, dl, palette):
    floor = float('inf')

    def visit(cursor):
        nonlocal floor
        bone = 0
        while True:
            w,q = u('>2I',mesh,cursor)
            cursor += 8
            op = w>>24
            if op==0xdf:
                return
            if op==0xde:
                visit(q&0xffffff)
            if op==0xda:
                bone = (q&0xffffff)//64
            if op==1:
                for j in range((w>>12)&255):
                    point = u('>3h',mesh,(q&0xffffff)+j*16)
                    floor = min(floor,palette[bone][1]@[*point,1])

    visit(dl)
    for j in range(len(palette)):
        palette[j] = palette[j].copy()
        palette[j][1,3] -= floor


def costume(b, actor, out):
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
        # The Day 2 bartender is Wawario. His model is stored in the
        # En_Tab replacement, independently of Wario at the ranch.
        assert actor==0x263 and u('>I',overlay,info)[0]==info
        data, dl, last = u('>3I', overlay, info+16)
        bones = 16
        assert last==0xe9f0
    mesh = bytearray(overlay[data:data+last])
    if actor==0x263:
        name,source,height = 'wawario','Quellen/wawario_geo.bin',78
        head,arms,legs = (2,3),((4,5,6),(7,8,9)),((10,11,12),(13,14,15))
    else:
        name = 'wawaluigi'
        source = 'Quellen/Farmer-Lotterie/Wawaluigi/wawaluigi_geo.bin'
        height = 92
        head,arms,legs = (2,3,4),((5,6,7),(8,9,10)),((11,12,13),(14,15,16))
    rig = out/(name+'.bin')
    rig.write_bytes(subprocess.check_output(
        ['git','show','93d6244:media/Spielstand-Aktuell/'+source],
        cwd=Path(__file__).resolve().parents[2]))
    posed,bind,bottom,top=frames(rig,name)
    assert len(posed)==len(bind)==bones

    # DynOS supplies the authored axes. Both builds had the same forward
    # lean baked in from the idle animation. Undo it joint by joint, then
    # put the shoulders, hips, knees and ankles on symmetric axes.
    basis=np.array([[0.,0.,1.],[1.,0.,0.],[0.,1.,0.]])
    positions=np.array([basis@m[:3,3] for _,m in bind])
    scale=height*16/(top-bottom)
    normalize=np.diag([scale,scale,scale,1.])
    normalize[1,3]=-bottom*scale
    inverse_normalize=np.linalg.inv(normalize)
    palette=[np.eye(4) for _ in range(bones)]

    def place(j, axes, position):
        target=np.eye(4)
        target[:3,:3]=axes*.25
        target[:3,3]=position
        palette[j]=normalize@target@np.linalg.inv(posed[j][1])@inverse_normalize

    for j in (0,1,*head):
        place(j,basis,positions[j])

    for chains,is_arm in ((arms,True),(legs,False)):
        roots=positions[[chain[0] for chain in chains]]
        width=np.mean(abs(roots[:,0]))
        root_y,root_z=roots[:,1:].mean(axis=0)
        lengths=np.mean([np.linalg.norm(np.diff(positions[list(chain)],axis=0),axis=1)
                         for chain in chains],axis=0)
        for side,chain in zip((1,-1),chains):
            position=np.array([side*width,root_y,root_z])
            along=np.array([side,0.,0.]) if is_arm else np.array([0.,-1.,0.])
            for i,j in enumerate(chain):
                if is_arm:
                    second=np.array([0.,0.,-1.])
                    axes=np.column_stack([along,second,np.cross(along,second)])
                elif i==2:
                    # In the native shoes Y points toward the sole. Give
                    # both soles the same plane and point both toes forward.
                    down=np.array([0.,-1.,0.])
                    toe_axis=np.array([0.,0.,-side])
                    axes=np.column_stack([np.cross(down,toe_axis),down,toe_axis])
                    # The shoe mesh extends outward along its old local
                    # limb axis. Turn both long axes toward the same +Z.
                    forward=np.array([[0.,0.,-side],[0.,1.,0.],[side,0.,0.]])
                    axes=forward@axes
                else:
                    toe_axis=np.array([0.,0.,-side])
                    axes=np.column_stack([along,np.cross(toe_axis,along),toe_axis])
                place(j,axes,position)
                if i<len(lengths):
                    position+=along*lengths[i]
    costume_floor(mesh,dl,palette)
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
        align_chain(palette,chain,points,np.array([side,0.,0.]),original)
    upright=original[0][:3,:3].copy()
    upper_width=np.mean([abs(original[j][0,3]) for j in (1,3)])
    hip_y,knee_y=[np.mean([original[j][1,3] for j in pair]) for pair in ((1,3),(2,4))]
    for side,thigh,shin in ((1,1,2),(-1,3,4)):
        for bone,y in ((thigh,hip_y),(shin,knee_y)):
            palette[bone]=original[bone].copy()
            palette[bone][:3,:3]=upright
            palette[bone][:3,3]=[side*upper_width,y,7.2]
    palette[12]=original[12].copy()
    palette[12][:3,:3]=upright
    palette[12][0,3]=0.
    palette[12][2,3]=original[11][2,3]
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


def install_cast(b, bank, out):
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

    for j,actor,x,z in ((0,0x263,-143,3060),(1,0x4e,135,3060)):
        data,dl,palette = costume(b,actor,out)
        add_mesh(j,data,dl,palette,2,1/16,x,z)
    data,dl,palette = visitor(b)
    add_mesh(2,data,dl,palette,3,.0075,-145,2880,180)

    figures = [
        # Object, skeleton, idle, first arm, eye, mouth, X, Z
        (0xa7,0x15c28,0xa174,2,0x11ad8,0x14ad8,148,2745),  # Cremia
        (0x107,0x96e8,0xb09c,8,0x2950,0,-170,2410),  # Postman
    ]
    for j,(obj,skel,anim,arm,eye,mouth,x,z) in enumerate(figures,3):
        data,mat,cmds = pose(b,b,obj,skel,anim,arm,x,z,eye,t_pose=True)
        base = append(cast,data,16)
        row(j,z,base,append(cast,mat,16),wrap_dl(cast,cmds),base+eye,base+mouth,0)

    pack_into('>I',cast,32+2*32+28,rows)
    pack_into('>I',cast,32+3*32+28,5)
    extra = len(cast)-len(bank)+384
    bank[384:] = cast
    return extra
