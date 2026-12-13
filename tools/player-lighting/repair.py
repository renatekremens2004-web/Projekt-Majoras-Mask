"""Light the existing player meshes; retain geometry, UVs, textures and alpha."""
from struct import unpack_from as u,pack_into
from collections import defaultdict
import math

def repair(data,skeleton):
 raw=bytearray(data);table=u('>I',raw,skeleton)[0]&0xffffff;count=raw[skeleton+4]
 limbs=[u('>I',raw,table+j*4)[0]&0xffffff for j in range(count)];world={};matrices=[];roots=[]
 def visit(j,parent):
  if j==255:return
  at=limbs[j];xyz=u('>3h',raw,at);pos=tuple(a+b for a,b in zip(parent,xyz));world[j]=pos
  dl=u('>I',raw,at+8)[0]
  if dl:matrices.append(pos);roots.extend([dl,u('>I',raw,at+12)[0]])
  visit(raw[at+6],pos);visit(raw[at+7],parent)
 visit(0,(0,0,0));cache={};geometry=0x20000;matrix=0;faces=[];geometry_commands=set();vertex_refs={};seen=set();active=[]
 def run(ptr,depth=0):
  nonlocal geometry,matrix
  if not ptr or ptr>>24!=6:return
  assert ptr not in active,(hex(ptr),[hex(p)for p in active]);active.append(ptr)
  pc=ptr&0xffffff
  while pc+8<=len(raw):
   a,b=u('>II',raw,pc);op=a>>24
   if op==0xdf:active.pop();return
   if op==0xde:
    run(b,depth+1)
    if a>>16&255:active.pop();return
   elif op==0xd9:
    geometry=(geometry&(a&0xffffff))|b;geometry_commands.add(pc)
   elif op==0xda and b>>24==13:
    matrix=(b&0xffffff)//64;assert matrix<len(matrices)
   elif op==1:
    n=(a>>12)&255;first=((a&4095)>>1)-n
    if b>>24==6:
     start=b&0xffffff;assert 0<n<=32 and start+16*n<=len(raw)
     for k in range(n):cache[first+k]=(start+16*k,matrix)
   elif op in(5,6):
    groups=[a]if op==5 else[a,b]
    for bits in groups:
     ids=[(bits>>shift&255)//2 for shift in(16,8,0)]
     if not geometry&0x20000 and all(k in cache for k in ids):
      refs=[cache[k]for k in ids];faces.append(refs)
   pc+=8
 for root in dict.fromkeys(roots):run(root)
 sums=defaultdict(lambda:[0.,0.,0.]);fallback={};keys={}
 def vertex(ref):
  at,m=ref;xyz=u('>3h',raw,at);return tuple(x+y for x,y in zip(xyz,matrices[m]))
 for refs in faces:
  pts=[vertex(r)for r in refs];a,b,c=pts;ab=[b[k]-a[k]for k in range(3)];ac=[c[k]-a[k]for k in range(3)];n=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]];ln=math.sqrt(sum(v*v for v in n))
  if ln<1e-8:continue
  n=[v/ln for v in n]
  for i,ref in enumerate(refs):
   at,_=ref;point=pts[i];key=point+u('>2h',raw,at+8);keys[ref]=key;fallback[key]=n
   ab=[pts[(i+1)%3][k]-point[k]for k in range(3)];ac=[pts[(i+2)%3][k]-point[k]for k in range(3)];den=math.sqrt(sum(v*v for v in ab)*sum(v*v for v in ac));angle=math.acos(max(-1,min(1,sum(x*y for x,y in zip(ab,ac))/den)))if den else 0
   for k in range(3):sums[key][k]+=n[k]*angle
 normals=defaultdict(list)
 for ref,key in keys.items():
  vec=sums[key];ln=math.sqrt(sum(v*v for v in vec))
  if ln<1e-8:vec=fallback[key];ln=1
  normals[ref[0]].append([v/ln for v in vec])
 allowed=set()
 for at,values in normals.items():
  n=[sum(v[k]for v in values)for k in range(3)];ln=math.sqrt(sum(v*v for v in n))
  if ln<1e-6:n=values[0];ln=1
  raw[at+12:at+15]=bytes(round(v/ln*127)&255 for v in n);allowed.update(range(at+12,at+15))
 for at in geometry_commands:
  a,b=u('>II',raw,at);pack_into('>I',raw,at+4,b|0x20000);allowed.update(range(at+4,at+8))
 changed=[i for i,(a,b)in enumerate(zip(data,raw))if a!=b];assert set(changed)<=allowed
 assert normals and faces
 return raw,dict(verticesWithRebuiltNormals=len(normals),unlitTriangles=len(faces),geometryCommands=len(geometry_commands),modifiedBytes=len(changed),geometryUVTextureAlphaAndSkeletonUnchanged=True,nativeRoomLightingEnabled=True)
