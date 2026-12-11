"""Restore native vertex normals without altering the supplied mesh or palette."""
import math,re
from collections import defaultdict

def lit_source(source):
 pattern=re.compile(r'\{\{\{(-?\d+),(-?\d+),(-?\d+)\},0,\{(-?\d+),(-?\d+)\},\{(\d+),(\d+),(\d+),(\d+)\}\}\}')
 matches=list(pattern.finditer(source));vertices=[tuple(map(int,m.groups()))for m in matches]
 assert len(vertices)==756
 cache={};triangles=[]
 for line in source.split('Gfx gStarwalkerV51Role0DL[]={',1)[1].splitlines():
  m=re.search(r'gsSPVertex\(&\w+\[(\d+)\],(\d+),(\d+)\)',line)
  if m:
   first,n,dst=map(int,m.groups());cache.update((dst+j,first+j)for j in range(n))
  m=re.search(r'gsSP(1Triangle|2Triangles)\(([^)]+)\)',line)
  if m:
   values=[int(x)for x in m[2].split(',')]
   for off in range(0,len(values),4):triangles.append(tuple(cache[k]for k in values[off:off+3]))
 assert len(triangles)==565
 # Weld only identical position + UV. UV seams keep the outline separate.
 keys=[v[:5]for v in vertices];sums=defaultdict(lambda:[0.,0.,0.]);fallback={}
 for ids in triangles:
  a,b,c=[vertices[i][:3]for i in ids];u=[b[k]-a[k]for k in range(3)];v=[c[k]-a[k]for k in range(3)]
  normal=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];length=math.sqrt(sum(x*x for x in normal))
  if length<1e-8:continue
  normal=[x/length for x in normal]
  for corner,i in enumerate(ids):
   p=vertices[i][:3];q=vertices[ids[(corner+1)%3]][:3];r=vertices[ids[(corner+2)%3]][:3]
   u=[q[k]-p[k]for k in range(3)];v=[r[k]-p[k]for k in range(3)];scale=math.sqrt(sum(x*x for x in u)*sum(x*x for x in v))
   angle=math.acos(max(-1,min(1,sum(x*y for x,y in zip(u,v))/scale)))if scale else 0
   key=keys[i];fallback[key]=normal
   for k in range(3):sums[key][k]+=normal[k]*angle
 normals=[]
 for key in keys:
  n=sums[key];length=math.sqrt(sum(x*x for x in n))
  if length<1e-8:n=fallback[key];length=1
  normals.append(tuple(max(-127,min(127,round(x*127/length)))for x in n))
 chunks=[];start=0
 for m,v,n in zip(matches,vertices,normals):
  chunks.append(source[start:m.start()]);x,y,z,s,t,*_=v
  chunks.append('{{{%d,%d,%d},0,{%d,%d},{%d,%d,%d,255}}}'%(x,y,z,s,t,*[b&255 for b in n]));start=m.end()
 chunks.append(source[start:]);text=''.join(chunks)
 text=text.replace('gsSPClearGeometryMode(G_LIGHTING|','gsSPClearGeometryMode(').replace('gsSPSetGeometryMode(G_CULL_BACK|','gsSPSetGeometryMode(G_LIGHTING|G_CULL_BACK|')
 assert 'gsSPSetGeometryMode(G_LIGHTING|'in text
 return text,{'vertices':len(vertices),'triangles':len(triangles),'weldedNormalGroups':len(sums),'nativeLightingEnabled':True,'positionUVPaletteAndTopologyUnchanged':True}
