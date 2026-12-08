"""Add eight reveal transitions and 48 held-ball poses to the original GE motion table."""
from struct import unpack_from,pack
import numpy as np
import math

def build_golf_poses(src):
 assert len(src)==72*21*64
 out=bytearray(src)
 def decode(b):
  a=np.array(unpack_from('>16h',b,0),dtype=float)+np.array(unpack_from('>16H',b,32))/65536
  return a.reshape(4,4).T
 factor=65/1.848764*16
 pivot=np.array([(.168+.04)*factor,(1.469+.004316)*factor,(-.142+.12)*factor])
 for base,angle in [(0,j*65/7)for j in range(8)]+[(j,65)for j in range(48)]:
  a=-math.radians(angle);R=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);T=np.eye(4);T[:3,:3]=R;T[:3,3]=pivot-R@pivot
  for mi in range(21):
   D=decode(src[(base*21+mi)*64:(base*21+mi+1)*64]);D=T@D if mi in [2,14,15,16]else D
   f=np.round(D.T.reshape(-1)*65536).astype(np.int64);out.extend(pack('>16H16H',*((f>>16)&65535),*(f&65535)))
 return bytes(out)
