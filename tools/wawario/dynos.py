"""Read the uploaded DynOS binary; data only, no Lua execution."""
from pathlib import Path
from struct import unpack_from as u
import zlib,json,sys
class Dynos:
 def __init__(self,path):
  raw=Path(path).read_bytes();assert raw[:8]==b'DYNOSBIN';self.d=zlib.decompress(raw[16:]);self.at=0;self.nodes={};self.types={}
  while self.at<len(self.d):
   t=self.read('B');name=self.string();self.types[name]=t
   if t==3:
    n=self.read('I');v=[]
    for i in range(n):v.append(self.read('3hH2h4B'))
    self.nodes[name]=v
   elif t in(4,5):
    n=self.read('I');a=[]
    for i in range(n):
     if t==4:a.append((self.read('I'),self.pointer(self.read('I'))))
     else:a.append(self.pointer(self.read('I')))
    self.nodes[name]=a
   elif t==2:
    n=self.read('I');assert n!=0x52584554;self.nodes[name]=self.d[self.at:self.at+n];self.at+=n
   elif t in(1,18,19,24):
    size={1:24,18:12,19:8,24:12}[t];self.nodes[name]=self.d[self.at:self.at+size];self.at+=size
   else:raise ValueError((self.at,t,name))
 def read(self,fmt):
  import struct
  r=u('<'+fmt,self.d,self.at);self.at+=struct.calcsize('<'+fmt);return r[0]if len(r)==1 else r
 def string(self):
  n=self.read('B');s=self.d[self.at:self.at+n].decode();self.at+=n;return s
 def pointer(self,w):
  if w==0x52544e50:return (self.string(),self.read('I'))
  if w==0x434e5546:return ('FUNCTION',self.read('I'))
  return w
if __name__=='__main__':
 x=Dynos(sys.argv[1]);print([(n,x.types[n],len(v))for n,v in x.nodes.items()]);
 for n,t in x.types.items():
  if t==5:print('GEO',n,x.nodes[n])
