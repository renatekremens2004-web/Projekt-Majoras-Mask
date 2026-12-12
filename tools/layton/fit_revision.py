import sys,struct,json
from pathlib import Path
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,romio
from reader import place
from hat_install import replace_yar
from PIL import Image
source,icon,output=map(Path,sys.argv[1:]);b=Builder(source.read_bytes());d=bytearray(b.r.read(678));done=set();verts=set()
def dl(at):
 while at not in done:
  done.add(at);a,z=struct.unpack_from('>2I',d,at)
  if a>>24==1:verts.update((z&0xffffff)+j*16 for j in range((a>>12)&255))
  if a>>24==0xde:dl(z&0xffffff)
  if a>>24==0xdf:return
  at+=8
dl(0x1a0)
assert max(struct.unpack_from('>3h',d,a)[1]for a in verts)==-750,'Expected original hat fit; do not apply twice'
for at in verts:
 x,y,z=struct.unpack_from('>3h',d,at);struct.pack_into('>3h',d,at,round((x-200)*.9+200),round((y+750)*.9-630),round(z*.9))
vr=place(b,678,d);struct.pack_into('>2I',b.code,0x11d420+0x1de*8,*vr)
im=Image.open(icon).convert('RGBA').resize((32,32),Image.Resampling.LANCZOS)
place(b,27,replace_yar(bytes(b.r.read(27)),0x36,im.tobytes()),grow=False,compress=False)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);output.write_bytes(b.r.data)
print('hat vertices',len(verts),'scaled 90%, seated 120 local units lower; native icon slot 0x36')
