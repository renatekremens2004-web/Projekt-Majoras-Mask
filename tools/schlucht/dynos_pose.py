"""Read the neutral and frame-zero transforms of the supplied DynOS figures."""
from pathlib import Path
import math
import re
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/'wawario'))
from dynos import Dynos

# Reuse the converter's geometry-layout parser and transform convention.
_layout = runpy.run_path(str(HERE/'wawario/model.py'))
graph, rotation, signed = (_layout[key] for key in ('graph','rotation','signed'))


def frames(source, name):
    model = Dynos(source)
    animation = (HERE/'wawario/idle_C5.inc.c').read_text()
    record = lambda key: re.findall(r'0x([A-Fa-f0-9]+)',animation.split(f'anim_C5_{key}[] = {{')[1].split('}')[0])
    indices = [int(x,16) for x in record('indices')]
    values = [signed(int(x,16)) for x in record('values')]

    def read_pose(neutral):
        channel, draws = 0, []
        def read_angles():
            nonlocal channel
            result = [values[indices[channel+k*2+1]] for k in range(3)]
            channel += 6
            return np.zeros(3) if neutral else np.array(result)

        def walk(nodes,matrix):
            nonlocal channel
            for row,children in nodes:
                w=row[0]
                op=w&255
                p=w>>8&255
                m=matrix.copy()
                dl=None
                xyz=lambda:[signed(w>>16),signed(row[1]&65535),signed(row[1]>>16)]
                if op in (0x11,0x14):
                    t=np.eye(4);t[:3,3]=xyz();m=m@t
                if op==0x13:
                    trans=np.array(xyz(),dtype=float)
                    if channel==0:
                        trans+=read_angles()
                    a,b,c=read_angles()*math.pi/32768
                    cx,sx=math.cos(a),math.sin(a)
                    cy,sy=math.cos(b),math.sin(b)
                    cz,sz=math.cos(c),math.sin(c)
                    t=np.eye(4)
                    t[:3,:3]=[[cy*cz,sx*sy*cz-cx*sz,cx*sy*cz+sx*sz],
                               [cy*sz,sx*sy*sz+cx*cz,cx*sy*sz-sx*cz],
                               [-sy,sx*cy,cx*cy]]
                    t[:3,3]=trans
                    m=m@t
                if op==0x12:
                    m=m@rotation(xyz())
                if op==0x10:
                    layout=p>>4&7
                    if layout==0:
                        v=[signed(z) for word in row[1:4] for z in (word&65535,word>>16)]
                        t=rotation(v[3:]);t[:3,3]=v[:3]
                    elif layout in (1,2):
                        t=np.eye(4) if layout==1 else rotation(xyz())
                        t[:3,3]=xyz() if layout==1 else [0,0,0]
                    else:
                        t=rotation([0,signed(w>>16),0])
                    m=m@t
                if op==0x1d:
                    m=m@np.diag([row[1]/65536]*3+[1.])
                if op==0x13:
                    dl=row[2]
                if op==0x15:
                    dl=row[1]
                if op in (0x10,0x11,0x12,0x14,0x1d) and p&128:
                    dl=row[-1]
                if isinstance(dl,tuple) and '_Wing_' not in dl[0]:
                    draws.append((dl[0],m.copy()))
                if op in (0,2):
                    walk(graph(model,row[1][0]),m)
                walk(children[:1] if op==0xe else children,m)
        walk(graph(model,name+'_geo'),np.eye(4))
        assert channel==126
        return draws

    posed,bind=read_pose(False),read_pose(True)
    def points(name,m,cache):
        for w,q in model.nodes[name]:
            op=w>>24
            if op==0xde:
                yield from points(q[0],m,cache)
            elif op==1:
                n=(w>>12)&255
                first=((w>>1)&127)-n
                cache.update({first+j:v for j,v in enumerate(model.nodes[q[0]][q[1]:q[1]+n])})
            elif op in (5,6):
                for bits in ([w] if op==5 else [w,q]):
                    for shift in (17,9,1):
                        v=cache[bits>>shift&127]
                        yield m@[*v[:3],1]
    vertex=np.array([v for dl,m in posed for v in points(dl,m,{})])
    return posed,bind,vertex[:,1].min(),vertex[:,1].max()
