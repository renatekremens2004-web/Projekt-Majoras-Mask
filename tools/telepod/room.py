"""Local display-list surgery; preserve room walls, floor, actors and exits."""
from struct import unpack_from,pack_into
from collections import Counter

def mesh_lists(data):
 h=next(unpack_from('>I',data,o+4)[0]&0xffffff for o in range(0,0x40,8)if data[o]==0xa)
 assert data[h]==2
 n=data[h+1];ptr=unpack_from('>I',data,h+4)[0]&0xffffff
 return [(ptr+j*16,*unpack_from('>4h2I',data,ptr+j*16))for j in range(n)]

def commands(data,start,seen=None):
 seen=set()if seen is None else seen
 if start in seen:return
 seen.add(start)
 for o in range(start,len(data)-7,8):
  a,b=unpack_from('>2I',data,o);yield o,a,b
  if a>>24==0xde and b>>24==3:yield from commands(data,b&0xffffff,seen)
  if a>>24==0xdf or a==0xde010000:return

def triangles(data,dl):
 cache={};out=[]
 for off,a,b in commands(data,dl):
  if a>>24==1:
   assert b>>24==3
   n=(a>>12)&255;end=(a>>1)&127
   for j in range(n):cache[end-n+j]=unpack_from('>3h',data,(b&0xffffff)+j*16)
  if a>>24 in[5,6]:
   for word in([a,b]if a>>24==6 else[a]):
    out.append((off,tuple(cache[((word>>shift)&255)//2]for shift in[16,8,0])))
 return out

def in_bay(t):
 c=[sum(v[k]for v in t)/3 for k in range(3)]
 if not(18<c[0]<131 and 0<c[2]<240):return False
 if all(v[1]==0 for v in t)or all(v[1]==156 for v in t):return False
 if all(v[0]>=131 for v in t)or all(v[2]>=239 for v in t):return False
 return True

def clear_zone(data):
 removed=[];drop={}
 for off,x,y,z,r,opa,xlu in mesh_lists(data):
  for dl in[opa,xlu]:
   if not dl:continue
   for cmd,t in triangles(data,dl&0xffffff):drop.setdefault(cmd,[]).append(in_bay(t))
 for off,bits in drop.items():
  if not any(bits):continue
  a,b=unpack_from('>2I',data,off);words=[a,b]if a>>24==6 else[a]
  keep=[w for w,d in zip(words,bits)if not d]
  pack_into('>2I',data,off,0x05000000|(keep[0]&0xffffff)if keep else 0,0)
  removed.append({'command':off,'triangles':sum(bits)})
 return removed

if __name__=='__main__':
 import sys
 from pathlib import Path
 d=Path(sys.argv[1]).read_bytes()
 for off,x,y,z,r,op,xl in mesh_lists(d):
  tris=[]
  for dl in[op,xl]:
   if dl:tris+=triangles(d,dl&0xffffff)
  vs=[v for _,t in tris for v in t];bounds=[[min(v[k]for v in vs),max(v[k]for v in vs)]for k in range(3)]if vs else[]
  print(hex(off),(x,y,z,r),len(tris),bounds)
