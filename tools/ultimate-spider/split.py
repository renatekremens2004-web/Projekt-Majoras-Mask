"""Split immutable RSP data into small independently allocated banks, without reducing geometry."""
from pathlib import Path
from struct import unpack_from as u,pack
import sys,json
root=Path(sys.argv[1]);m=json.loads((root/'mesh.json').read_text());raw=(root/'mesh.bin').read_bytes();dls={};order=[]
def visit(at):
 if at in dls:return
 cmds=[];dls[at]=cmds;order.append(at)
 while True:
  a,b=u('>2I',raw,at);cmds.append((a,b));at+=8
  if a>>24==0xde:visit(b&0xffffff)
  if a>>24==0xdf:break
visit(m['display']);offsets={};dl=bytearray();vtx=[bytearray(),bytearray()];tex=bytearray();vmap={};tmap={}
for at in order:offsets[at]=len(dl);dl.extend(bytes(len(dls[at])*8))
def add(bank,cache,data):
 if data not in cache:cache[data]=len(bank);bank.extend(data)
 return cache[data]
for at in order:
 p=offsets[at]
 for a,b in dls[at]:
  if a>>24==0xde:b=0x0b000000|offsets[b&0xffffff]
  elif a>>24==1:
   n=(a>>12)&255;v=b&0xffffff;data=raw[v:v+n*16]
   if data not in vmap:
    bank=0 if len(vtx[0])+len(data)<=28672 else 1;vmap[data]=(bank,len(vtx[bank]));vtx[bank].extend(data)
   bank,off=vmap[data];b=([0x0d000000,0x0f000000][bank])|off
  elif a>>24==0xfd:
   v=b&0xffffff;b=0x0e000000|add(tex,tmap,raw[v:v+2048])
  dl[p:p+8]=pack('>2I',a,b);p+=8
(root/'dl.bin').write_bytes(dl);(root/'vertices.bin').write_bytes(vtx[0]);(root/'vertices2.bin').write_bytes(vtx[1]);(root/'textures.bin').write_bytes(tex);m.update(splitDisplay=offsets[m['display']],dlBytes=len(dl),vertexBytes=len(vtx[0]),vertex2Bytes=len(vtx[1]),textureBytes=len(tex));(root/'mesh.json').write_text(json.dumps(m,indent=2));print({k:m[k]for k in('dlBytes','vertexBytes','textureBytes')})
