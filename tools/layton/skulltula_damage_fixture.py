import sys
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from reader import *
from build_native import Builder,append,headers,write_scene
source,output=map(Path,sys.argv[1:]);b=Builder(source.read_bytes());r=bytearray(b.r.read(1306));s=bytearray(b.r.read(1305));old=b.r.entries[1306][:2]
for at,op,n,ptr in list(headers(r)):
 p=ptr&0xffffff
 if op==1:
  v=append(r,r[p:p+n*16]+pack('>H6hH',0x24,-81,200,30,0,0,0,0x3f),4);r[at+1]=n+1;pack_into('>I',r,at+4,0x03000000|v)
 if op==11:
  objs=list(u('>'+str(n)+'H',r,p));objs=list(dict.fromkeys(objs+[0x20]));v=append(r,pack('>'+str(len(objs))+'H',*objs),4);r[at+1]=len(objs);pack_into('>I',r,at+4,0x03000000|v)
new=place(b,1306,r)
for at,op,n,ptr in headers(s,2):
 if op==4:
  for j in range(n):
   p=(ptr&0xffffff)+j*8
   if u('>2I',s,p)==old:pack_into('>2I',s,p,*new)
write_scene(b,0x27,place(b,1305,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);output.write_bytes(b.r.data)
