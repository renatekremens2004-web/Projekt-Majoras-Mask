"""Read a reference pose from the native MM skeleton and animation."""
from struct import unpack_from
from math import sin,cos,pi
import numpy as np


def matrices(data,animation=0x1860):
    _,frames,joints,_=unpack_from('>H2xIIH',data,animation)
    pose=[]
    for i in range(17):
        indices=unpack_from('>3H',data,(joints&0xffffff)+6*i)
        pose.append([unpack_from('>h',data,(frames&0xffffff)+2*j)[0] for j in indices])
    result={}
    def walk(i,parent):
        x,y,z,child,sibling,_=unpack_from('>3hBBI',data,0x9d70+i*12)
        translation=pose[0] if i==0 else (x,y,z)
        a,b,c=[v*pi/32768 for v in pose[i+1]]
        rx=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
        ry=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])
        rz=np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])
        matrix=np.eye(4)
        matrix[:3,:3]=rz@ry@rx
        matrix[:3,3]=translation
        matrix=parent@matrix
        result[i+1]=matrix
        if child!=255:walk(child,matrix)
        if sibling!=255:walk(sibling,parent)
    walk(0,np.eye(4))
    return result
