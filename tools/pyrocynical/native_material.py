"""64px CI4 source atlases; keep shader alpha masks opaque and use native normals."""
from PIL import Image
from struct import pack
from collections import defaultdict
from build_native import append,segment_ptr
from helpers import batches,tri_bits

def model(room,source,cache,vertex_pack):
 groups=defaultdict(list)
 for name,t in source['faces']:groups[name].append(t)
 roots=[]
 for name,tris in groups.items():
  raw=bytes.fromhex(source['materials'][name][0]);im=Image.frombytes('RGBA',(64,64),raw).convert('RGB');q=im.quantize(colors=16,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);idx=list(q.getdata());pal=q.getpalette();pal+=([0]*max(0,48-len(pal)))
  tex=segment_ptr(3,append(room,bytes((idx[j]<<4)|idx[j+1]for j in range(0,len(idx),2)),16));colors=[]
  for j in range(16):
   r,g,b=pal[j*3:j*3+3];colors.append(((r>>3)<<11)|((g>>3)<<6)|((b>>3)<<1)|1)
  palette=segment_ptr(3,append(room,pack('>16H',*colors),16))
  calls=[(0xe7000000,0),(0xe3001001,0x8000),(0xd9ffffff,0x00020000),(0xd7000002,0xffffffff),(0xfd500000,tex),(0xf5500000,0x07000000),(0xe6000000,0),(0xf3000000,0x073ff200),(0xe7000000,0),(0xf5400800,0x00018060),(0xf2000000,0x000fc0fc),(0xfd100000,palette),(0xe8000000,0),(0xf5000100,0x07000000),(0xe6000000,0),(0xf0000000,0x0703c000),(0xe7000000,0),(0xfc127fff,0xfffff239),(0xe200001c,0x00552078),(0xe2001e01,0)]
  for vv,tt in batches(tris):
   address=vertex_pack(vv);calls.append((0x01000000|(len(vv)<<12)|(len(vv)<<1),address))
   for j in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[j]),tri_bits(*tt[j+1]))if j+1<len(tt)else(0x05000000|tri_bits(*tt[j]),0))
  calls.append((0xdf000000,0));roots.append(segment_ptr(3,append(room,b''.join(pack('>2I',*v)for v in calls),8)))
 return append(room,b''.join(pack('>2I',0xde000000,p)for p in roots)+pack('>2I',0xdf000000,0),8)
