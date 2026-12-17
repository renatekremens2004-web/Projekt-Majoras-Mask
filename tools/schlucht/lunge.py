"""Bake the weighted FBX hand at the native PAL update rate, in Link's camera basis."""
import json
from struct import pack
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, RotationSpline
from install import append, wrap_dl, model

IMPACT=48
LAST=72
# World units relative to Link. +Z points towards the camera.
# tick, palm center, XYZ orientation (degrees). The first sweep misses.
FLIGHT=[
 (0, 330,195,-855,  20,-47,-26),
 (4, 195,116,-552,  34,-54,-35),
 (8,  28, 93,-276,  45,-62,-21),
 (11,-133,112,-121, 55,-67,-12),
 (15,-318,246,-92,  40,-86, 28),
 (19,-126,399,-238,-14,-65, 98),
 (22,  82,326,-299,-57,-22,141),
 (24,  60,202,-249,-70, -5,153),
 (26,  21, 99,-108,-69,  5,164),
 (28,  -1, 90,  27,-61,  9,177),
 (30,  -5, 85,  45,-59,  7,187),
 (33,  -3, 75,  26,-47,  5,206),
 (36,  19, 84, -16,-35, 14,238),
 (40,  26,114, -61,-17, 15,295),
 (43,  12,131, -48,  8, -9,337),
 (45,   5,116, -25, 16,-25,352),
 (47,   0, 59,  -6, 12,-32,358),
 (48,   0, 15,   0,  0,-34,360),
]
# Stop the vertical velocity at contact instead of easing into the floor.
RECOIL=[
 FLIGHT[-1],
 (49, -1,13,  2,-2,-35,361),
 (51, -2,20,  4, 3,-36,363),
 (54, -2,16,  5, 0,-36,361),
 (57,  0,18,  6, 1,-34,360),
 (60,  4,30,  4,10,-29,362),
 (64, 18,74,-12,28,-19,372),
 (68, 51,153,-34,49, 7,389),
 (72,101,278,-61,63,38,406),
]
# Bend and abduction envelopes. Each digit leads or trails its neighbour.
GRIP=[
 (0,.87,.10),(6,.31,.50),(10,.03,1.),(15,.91,.08),
 (21,.98,0.),(24,.81,.19),(27,.00,1.),(29,.03,1.),
 (34,1.,.04),(37,.9,.03),(42,.21,.76),(46,.14,.95),
 (48,0.,.86),(50,.18,.75),(54,.02,.66),(57,.09,.63),
 (62,.70,.2),(65,.85,.11),(70,.50,.4),(72,.2,.77)
]


def motion(keys):
    a=np.asarray(keys)
    pos=PchipInterpolator(a[:,0],a[:,1:4])
    rot=RotationSpline(a[:,0],Rotation.from_euler('xyz',a[:,4:],degrees=True))
    return lambda t:(pos(t),rot(t).as_matrix())


def normalized(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)


def animate(rig):
    joints=rig['joints']
    bind=np.array([v['pos'] for v in rig['vertices']])
    faces=np.array(rig['faces'])
    weights=np.zeros((len(bind),len(joints)))
    for i,v in enumerate(rig['vertices']):
        for j,w in v['weights']:weights[i,j]=w
    weights/=weights.sum(axis=1,keepdims=True)
    names=['Thumb','Pointer','Middle','Ring','Pinky']
    assert len(joints)==22 and len(bind)==241 and faces.shape==(474,3)
    grip=PchipInterpolator(np.array(GRIP)[:,0],np.array(GRIP)[:,1:])
    inbound,outbound=motion(FLIGHT),motion(RECOIL)
    for t in range(LAST+1):
        center,rot=(inbound if t<=IMPACT else outbound)(t)
        transforms=[]
        for j,bone in enumerate(joints):
            local=np.eye(4)
            digit,_,suffix=bone['name'].partition('.')
            if digit in names:
                d=names.index(digit)
                k=int(suffix or '0')
                # The last phalanx follows the knuckle. All five flatten on impact.
                lag=(1.16,.65,.0,.38,.87)[d]+.21*k
                if 44<=t<=54:lag*=min(1,abs(t-IMPACT)*.25)
                curl,fan=grip(max(0,t-lag))
                if d==0:
                    flex=(-9,-6,-12,-8)[k]+curl*(18,14,15,12)[k]
                    spread=fan*(27,6,0,0)[k]-curl*(21,10,5,0)[k]
                else:
                    flex=(-14,-13,-18,-10)[k]+curl*(39,29,30,19)[k]
                    spread=(0,19,4,-10,-24)[d]*fan if k==0 else 0
                pivot=np.array(bone['center'])
                m=Rotation.from_euler('xy',[flex,spread],degrees=True).as_matrix()
                local[:3,:3]=m
                local[:3,3]=pivot-m@pivot
            if bone['parent']>=0:local=transforms[bone['parent']]@local
            transforms.append(local)
        skin=np.einsum('ij,jkm->ikm',weights,np.asarray(transforms)[:,:3,:])
        points=np.einsum('ijk,ik->ij',skin,np.column_stack([bind,np.ones(len(bind))]))
        points=(points-[0,0,.796])@rot.T*108+center
        if t>=25:
            # Give the tips a contact plane while the wrist pushes down.
            points[:,1]=np.maximum(points[:,1],1.25)
        # Recompute normals from the deformed glove. Cool overhead light,
        # red bounce from the floor and a thin highlight along the cuff.
        a,b,c=points[faces].transpose(1,0,2)
        normals=np.zeros_like(points)
        face=normalized(np.cross(b-a,c-a))
        for col in faces.T:np.add.at(normals,col,face)
        normals=normalized(normals)
        key=np.maximum(0,normals@normalized(np.array([-.52,.67,.63])))
        fill=np.maximum(0,normals@normalized(np.array([.76,.43,-.53])))
        red=np.maximum(0,-normals[:,1])*(.36+.64*np.exp(-np.maximum(0,points[:,1])/56))
        spec=np.maximum(0,normals@normalized(np.array([-.32,.38,.86])))**16
        rgb=np.array([64,58,87])+np.outer(key,[179,181,170])+np.outer(fill,[124,116,152])
        rgb+=np.outer(red,[165,12,16])+np.outer(spec,[47,50,53])
        rgb*=min(1.,.42+max(0,t)*.056)
        yield points,np.clip(rgb,0,255)


def bake(buf,path):
    rig=json.loads(path.read_text())
    commands=[*model.OPA,(0xd7000000,0),model.SHADE]
    remap=bytearray()
    for vertices,tris in model.batches([[(i,)for i in tri]for tri in rig['faces']]):
        n=len(vertices)
        commands.append((0x01000000|n<<12|n<<1,0x0c000000+len(remap)*16))
        remap.extend(i for i, in vertices)
        for k in range(0,len(tris),2):
            first=model.tri_bits(*tris[k])
            if k+1==len(tris):commands.append((0x05000000|first,0))
            else:commands.append((0x06000000|first,model.tri_bits(*tris[k+1])))
    assert 241<=len(remap)<=512
    index=append(buf,pack('>HH',len(remap),LAST)+remap,8)
    data=bytearray()
    for xyz,rgb in animate(rig):
        coords=np.rint(xyz*16).astype(np.int32)
        assert np.max(abs(coords))<32768
        r,g,b=np.rint(rgb*31/255).astype(np.int32).T
        colors=(r<<10)|(g<<5)|b
        data+=np.column_stack([coords,colors]).astype('>i2').tobytes()
    assert len(data)==241*8*(LAST+1)
    return wrap_dl(buf,commands),index,append(buf,data,16)
