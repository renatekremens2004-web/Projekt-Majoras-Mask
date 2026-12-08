"""Check actual serialized skin geometry at the previously cracked head seams."""
import sys,json
from pathlib import Path
from struct import unpack_from
from collections import Counter,defaultdict
from build import Builder

def triangles(root):
 r=Builder((root/'test.z64').read_bytes()).r;data=r.read(1569)
 info=json.loads((root/'metadata.json').read_text())['actor']['info']
 mesh=info+unpack_from('>i',data,info+12)[0];model=unpack_from('>I',data,info+16)[0]
 def commands(off):
  while True:
   a,b=unpack_from('>2I',data,off);off+=8;yield a,b
   if a>>24==0xdf:return
 cache={};bone=0;out=[]
 for a,b in commands(mesh+model):
  if a>>24!=0xde:continue
  for a,b in commands(mesh+(b&0xffffff)):
   if a>>24==0xda:bone=(b&0xffffff)//64
   if a>>24==1:
    n=(a>>12)&255;end=(a>>1)&127
    for j in range(n):cache[end-n+j]=(unpack_from('>3h',data,mesh+(b&0xffffff)+j*16),bone)
   for word in ([a,b]if a>>24==6 else[a]if a>>24==5 else[]):out.append(tuple(cache[((word>>shift)&255)//2]for shift in[16,8,0]))
 return out,r

root=Path(sys.argv[1]);tris,r=triangles(root);edges=Counter();bones=defaultdict(set)
for tri in tris:
 p=[v[0]for v in tri];u=[p[1][k]-p[0][k]for k in range(3)];v=[p[2][k]-p[0][k]for k in range(3)]
 assert any([u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]),'zero-area skin face'
 for p,joint in tri:bones[p].add(joint)
 for a,b in zip(tri,tri[1:]+tri[:1]):edges[tuple(sorted([a,b]))]+=1
assert len({tuple(sorted(tri))for tri in tris})==len(tris),'duplicate skin faces'
assert all(len(joints)==1 for joints in bones.values()),'coincident vertices use different bones'
# Quantized vertices on the three known mismatched UV-island edges, including
# the newly shared intermediate vertex. These were unpaired in correction 2.
seams=[[(-41,1054,53),(-38,1057,53),(-31,1067,53)],
       [(-24,1062,-24),(-15,1064,-24),(-5,1066,-25)],
       [(-2,965,74),(1,965,74),(2,965,74)]]
for seam in seams:
 for a,b in zip(seam,seam[1:]):assert edges[tuple(sorted([(a,5),(b,5)]))]==2,('open head seam',a,b)
 assert edges[tuple(sorted([(seam[0],5),(seam[-1],5)]))]==0,'unsplit neighbour remains'
print('PASS',len(tris),'serialized skin triangles have nonzero area; coincident vertices use one bone; all three head UV seams have paired intermediate edges and no unsplit neighbour.')
if len(sys.argv)>2:
 old,oldrom=triangles(Path(sys.argv[2]));assert r.read(1570)==oldrom.read(1570),'TARDIS changed'
 print('PASS TARDIS overlay byte-for-byte unchanged from correction 2.')
