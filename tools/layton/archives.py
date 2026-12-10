from pathlib import Path
from struct import unpack_from as u
import sys

def decompress(d):
 h=u('<I',d)[0];n=h>>3;method=h&7;o=bytearray();at=4
 if method==0:return d[4:4+n]
 if method==1:
  while len(o)<n:
   flag=d[at];at+=1
   for bit in range(7,-1,-1):
    if len(o)>=n:break
    if flag>>bit&1:
     x,y=d[at:at+2];at+=2;count=(x>>4)+3;dist=((x&15)<<8|y)+1
     for _ in range(count):o.append(o[-dist])
    else:o.append(d[at]);at+=1
 elif method in (2,3):
  size=d[at];root=d[at+1];at+=2;tree=d[at:at+size*2];at+=size*2
  pos=root;node=0;values=[];i=0
  while len(values)<n*(2 if method==2 else 1):
   if i%32==0:code=u('<I',d,at)[0];at+=4
   direction=1 if code>>(31-i%32)&1 else 2
   node+=((pos&63)<<1)+2;leaf=pos>>(5+direction)&1;pos=tree[node-direction]
   if leaf:values.append(pos);pos=root;node=0
   i+=1
  o=bytes(values) if method==3 else bytes(values[i]|values[i+1]<<4 for i in range(0,len(values),2))
 else:raise ValueError(method)
 assert len(o)==n,(len(o),n)
 return bytes(o)

def xfsa(p,out):
 d=p.read_bytes();de,dh,fe,na,da,nd,nh,nf,unk=u('<5I2H2I',d,4)
 dirs=decompress(d[de:dh]);files=decompress(d[fe:na]);names=decompress(d[na:da])
 z=lambda at:names[at:names.index(0,at)].decode('shift_jis')
 for i in range(nd):
  crc,tmp,first,_,tmp2=u('<IIHHI',dirs,i*16);directory=z(tmp2>>14)
  for j in range(first,first+(tmp&16383)):
   crc,a,b=u('<III',files,j*12);name=directory+z((tmp>>14)+((a>>26<<9)|(b>>23)))
   offset=da+((a&0x3ffffff)<<4);size=b&0x7fffff
   print(name,size,d[offset:offset+8].hex())
   if out:
    dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(d[offset:offset+size])

def xpck(path,out):
 d=path.read_bytes();assert d[:4]==b'XPCK'
 count,info,names,data,infos,namess=u('<6H',d,4);count&=4095;info*=4;names*=4;data*=4;namess*=4
 ns=decompress(d[names:names+namess])
 out.mkdir(parents=True,exist_ok=True)
 for i in range(count):
  crc,na,off,size,hi,shi=u('<I3H2B',d,info+i*12);name=ns[na:ns.index(0,na)].decode()
  start=data+((hi<<16|off)<<2);size|=shi<<16
  (out/name).write_bytes(d[start:start+size]);print(name,size,d[start:start+8].hex())

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description='Extract supplied Level-5 XFSA/XPCK character archives')
 ap.add_argument('archive',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args()
 (xpck if a.archive.read_bytes()[:4]==b'XPCK' else xfsa)(a.archive,a.output)
