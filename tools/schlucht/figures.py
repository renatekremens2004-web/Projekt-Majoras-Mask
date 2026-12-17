"""Bake nine motionless, arms-out silhouettes directly from PAL and project geometry."""
import numpy as np
from scipy.spatial.transform import Rotation
from struct import unpack_from as u, pack, pack_into
import lunge
from install import append, model, wrap_dl

# object, skeleton, idle, left arm, face offsets, world X and Z
PEOPLE=[
 (0x0e2,0x12618,0x8b6c,2,0xe1e0,0xe6e0,-62,2980),
 (0x0b7,0x13928,0x9e58,16,0xffc8,0x12bc8,74,2934),
 (0x1a3,0x202f0,0x201bc,3,0x16ef8,0x17ef8,56,2790),
 (0x14c,0x17a84,0,13,0,0,-127,2175),
 (0x011,0x1e244,0,13,0,0x4000,-37,2200),
 (0x154,0xba24,0,13,0,0,40,2228),
 (0x14d,0x12c34,0,13,0,0x4000,104,2195),
]

def mtx(d):
    fixed=np.round(d.T.reshape(-1)*65536).astype(np.int64)
    return pack('>16H16H',*((fixed>>16)&65535),*(fixed&65535))

def commands(data,dl,eye):
    # Project replacements use chained display lists. Ran also calls a small
    # list through the current expression segment, just like her in-town model.
    pc=dl&0xffffff
    visited=set()
    while pc not in visited:
        visited.add(pc)
        w,q=u('>II',data,pc)
        pc+=8
        yield w,q
        if w>>24==0xdf:return
        if w>>24==0xde:
            if q>>24==8:q=0x06000000+eye+(q&0xffffff)
            if q>>24!=6:continue
            if w==0xde010000:pc=q&0xffffff
            else:yield from commands(data,q,eye)
    raise ValueError('cyclic display list')


def pose(pal,project,num,skel,anim,arm,x,z,eye,*,t_pose=False):
    source=project if num in (0x0e2,0x14c,0x154,0x14d) else pal
    vr=u('>II',source.code,0x11d420+8*num)
    data=source.r.read(next(j for j,e in enumerate(source.r.entries) if e[:2]==vr))
    pointer,n=u('>IB',data,skel)
    tree=[u('>3hBBI',data,u('>I',data,(pointer&0xffffff)+4*j)[0]&0xffffff) for j in range(n)]
    if not anim:
        angles=np.frombuffer(pal.r.read(6),dtype='>i2',offset=0x17d5c0,count=66).reshape(-1,3).astype(float)
        for j in (3,4,6,7):angles[j+1]=0
        for j in (5,8):angles[j+1]=(0,0,-16384)
        angles[2,1]=angles[10,1]=0
    else:
        frames,indices=u('>II',data,anim+4)
        angles=np.array([[u('>h',data,(frames&0xffffff)+2*v)[0]
                         for v in u('>3H',data,(indices&0xffffff)+6*j)] for j in range(n+1)])
    if num==0xe2:
        # Ran's idle frame has a crossed step. Lock the feet underneath
        # the hips and face the row with the pelvis square to the shoulders.
        angles[2]=(0,0,16384)
        angles[9]=0
        angles[10]=(0,0,-16384)
        angles[[11,12,14,15]]=0
        angles[[13,16]]=(0,0,-16384)
        angles[[5,8]]=0
    if t_pose:
        if num==0xa7:
            angles[2]=(0,0,16384)
            angles[9]=0
            legs=(11,12,14,15)
        else:
            angles[1,1]=0
            angles[8]=(0,0,-32768)
            angles[15]=0
            legs=(1,2,4,5)
    else:
        legs=()
    mats,dls=[],[]
    def walk(j,p,r):
        if j==255:return
        a,b,c,ch,si,dl=tree[j]
        loc=p+r@[a,b,c] if j else np.zeros(3)
        rot=r@Rotation.from_euler('xyz',angles[j+1]*(np.pi/32768)).as_matrix()
        is_arm=arm<=j<arm+6
        if t_pose and is_arm and (j-arm)%3==2:
            rot=r
        if (is_arm and (j-arm)%3!=2) or j in legs:
            unit=rot@tree[ch][:3]
            unit/=np.linalg.norm(unit)
            if j in legs:
                target=np.array([0.,-1.,0.])
            else:
                target=np.array([1.,0,0]) if j<arm+3 else np.array([-1.,0,0])
            axis=np.cross(unit,target)
            if np.linalg.norm(axis)>1e-8:
                rot=Rotation.from_rotvec(axis/np.linalg.norm(axis)*np.arccos(np.clip(unit@target,-1,1))).as_matrix()@rot
        if j==10 and num in (0x14c,0x14d,0x154):
            # Aim the fixed stare towards the center aisle. These heads use
            # different pivots and rest angles from the PAL Link skeleton.
            pitch,yaw={0x14c:(20,22),0x14d:(8,-22),0x154:(-2,-10)}[num]
            rot=Rotation.from_euler('xy',[pitch,yaw],degrees=True).as_matrix()@rot
        if dl:
            d=np.eye(4)
            d[:3,:3]=rot*.01
            d[:3,3]=loc*.01+[x,0,z]
            mats.append(d)
            dls.append(0 if not anim and j==19 else dl)
        walk(ch,loc,rot)
        walk(si,p,r)
    walk(0,np.zeros(3),np.eye(3))
    assert len(mats)==data[skel+8]
    floor=10000
    cmds=[]
    for j,dl in enumerate(dls):
        if not dl or data[dl&0xffffff]==0xdf:continue
        cmds.extend([(0xda380003,0x0d000000+j*64),(0xde000000,dl)])
        index=j
        for w,q in commands(data,dl,eye):
            if w>>24==0xda and q>>24==13:index=(q&0xffffff)//64
            if w>>24==1 and q>>24==6:
                for k in range(w>>12&255):
                    v=u('>3h',data,(q&0xffffff)+16*k)
                    floor=min(floor,mats[index][1]@[*v,1])
    assert -125<floor<20
    for m in mats:
        m[1,3]-=floor
        if num==0x154:
            origin=np.array([x,0,z])
            m[:3,:3]*=1.12
            m[:3,3]=origin+1.12*(m[:3,3]-origin)
    return data,b''.join(map(mtx,mats)),cmds


def duo(b):
    v,w,base,_,_,profile=u('>6I',b.code,0x109b20+0x2b*32)
    data=b.r.read(1568)[v-b.r.entries[1568][0]:w-b.r.entries[1568][0]]
    info=profile-base+32
    first,second,_,_,delta=u('>5I',data,info)
    size=u('>I',data,info+72)[0]
    mesh=data[info+delta:info+delta+size]
    assert len(mesh)==103072
    bones=[]
    for j in range(21):
        d=np.eye(4)
        for side,group in ((1,[2,14,15,16]),(-1,[3,17,18,19])):
            if j in group:
                pivot=np.array([side*115,838,-10])
                r=Rotation.from_euler('z',side*1.46).as_matrix()
                d[:3,:3]=r
                d[:3,3]=pivot-r@pivot
        bones.append(mtx(d))
    return mesh,b''.join(bones),(first,second)


def make(pal,project,glove,seq):
    # This bank is relative to segment 11 for the cast. The duo temporarily
    # maps the same segment to its shared mesh.
    buf=bytearray(32+9*32)
    def row(j,z,base,mat,dl,eye=0,mouth=0,kind=0):
        pack_into('>i7I',buf,32+j*32,z,base,mat,dl,eye,mouth,kind,0)
    for j,(num,skel,anim,arm,eye,mouth,x,z) in enumerate(PEOPLE):
        data,mat,cmds=pose(pal,project,num,skel,anim,arm,x,z,eye)
        base=append(buf,data,16)
        row(j,z,base,append(buf,mat,16),wrap_dl(buf,cmds),base+eye,base+mouth)
    mesh,bones,lists=duo(project)
    base=append(buf,mesh,16)
    palette=append(buf,bones,16)
    for j,dl in enumerate(lists):
        m=np.diag([(.0625,.0569)[j]]*3+[1.])
        m[:3,3]=[(-59,59)[j],0,2570]
        row(7+j,2570,base,append(buf,mtx(m),16),dl,palette,0,1)
    empty=append(buf,pack('>II',0xdf000000,0)*4,8)
    dl,index,frames=lunge.bake(buf,glove)
    pack_into(">2I",buf,24,index,frames)
    pack_into('>4I',buf,0,*seq,empty,dl)
    pack_into(">2I",buf,16,*blood(buf))
    return buf

def blood(buf):
    import random,math
    rng=random.Random(277)
    faces=[]
    def pool(x,z,r,long,angle):
        def point(dx,dz,c):
            return (round(x+math.cos(angle)*dx-math.sin(angle)*dz),0,
                    round(z+math.cos(angle)*dz+math.sin(angle)*dx),0,0,*c)
        edges=[]
        n=52 if r>200 else 7
        for j in range(n):
            a=2*math.pi*j/n
            k=rng.uniform(.78,1.15)
            edges.append(point(k*r*math.cos(a),k*long*math.sin(a),(138,0,8)))
        for j in range(n):faces.append((point(0,0,(91,0,6)),edges[j-1],edges[j]))
    pool(0,0,444,500,0)
    for j in range(72):
        a=rng.random()*6.283
        d=rng.uniform(408,1024)
        pool(math.cos(a)*d,math.sin(a)*d,rng.randint(10,31)*(5 if j<17 else 1),rng.randint(6,23),a)
    def dl(tris):
        return wrap_dl(buf,[*model.OPA,(0xd7000000,0),model.SHADE,*model.emit_mesh(buf,0x0b000000,tris)])
    puddle=dl(faces)
    # A bent sheet breaking into droplets, displayed only for the impact.
    spray=[]
    for j in range(167):
        a=rng.random()*6.283
        d=rng.uniform(200,1000)
        x,z=math.cos(a)*d,math.sin(a)*d
        y=rng.uniform(170,1120)*(1.23-d/2200)
        size=rng.uniform(9,53) if j>=29 else rng.uniform(37,76)
        tilt=math.atan2(y,x)
        rim=[]
        for i in range(7):
            phase=i*math.pi*2/7
            dx,dy=math.cos(phase),math.sin(phase)
            stretch=1 if dx>0 else (7 if j<29 else 1.8)
            u,v=dx*size*stretch,dy*size*(.35 if j<29 else .66)
            rim.append((round(x+u*math.cos(tilt)-v*math.sin(tilt)),
                        round(y+u*math.sin(tilt)+v*math.cos(tilt)),
                        round(z),0,0,round(197+55*dy),1,7))
        for i in range(2,len(rim)):
            spray.append((rim[0],rim[i-1],rim[i]))
    return puddle,dl(spray)
