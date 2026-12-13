from struct import unpack_from as u,pack_into
import json
from pathlib import Path

def model(b):
 vr=u('>2I',b.code,0x11d420+0xfd*8);slot=next(j for j,e in enumerate(b.r.entries)if e[:2]==vr);obj=bytearray(b.r.read(slot))
 layout=json.loads(Path(__file__).with_name('ghost-owl-layout.json').read_text());seen=set()
 def dl(at):
  if at in seen:return
  seen.add(at)
  for p in range(at,len(obj)-7,8):
   a,z=u('>2I',obj,p);op=a>>24
   if op==0xfc:pack_into('>2I',obj,p,0xfc119623,0xff2fffff)
   if op in(0xfa,0xfb):pack_into('>I',obj,p,0xfa000000)
   if op in(0xfa,0xfb):pack_into('>I',obj,p+4,0xb0e8ff90)
   if op==0xe2 and a&0xffffff==0x1c:pack_into('>I',obj,p+4,0x005049d8)
   if op==0xe2 and (a&255)==0x1c:pack_into('>I',obj,p+4,0x005049d8)
   if op==0xde and z>>24==6:dl(z&0xffffff)
   if op==0xdf:break
 for offset in layout['displayLists']:dl(offset)
 for at,n in layout['rgba16Textures']:
  for j in range(n):
   v=u('>H',obj,at+j*2)[0];lum=max((v>>11)&31,(v>>6)&31,(v>>1)&31);v=((lum//3+6)<<11)|((min(31,lum*2//3+8))<<6)|((min(31,lum+10))<<1)|(v&1);pack_into('>H',obj,at+j*2,v)
 return obj
