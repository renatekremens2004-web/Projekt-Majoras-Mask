import sys
from pathlib import Path
from struct import unpack_from,pack,pack_into
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'brundle-labor'),str(T/'layton')]
from build_native import Builder,get_command,append,romio
from reader import place
source=Path(sys.argv[1]);output=Path(sys.argv[2])
b=Builder(source.read_bytes())
s,e=unpack_from('>2I',b.code,0x11e980+11*16);slot=next(i for i,v in enumerate(b.r.entries)if v[0]==s);sc=bytearray(b.r.read(slot));_,n,ptr=get_command(sc,0,4);rs,re=unpack_from('>2I',sc,ptr);rslot=next(i for i,v in enumerate(b.r.entries)if v[0]==rs);room=bytearray(b.r.read(rslot));off,n,ap=get_command(room,0,1)
print(slot,rslot,n,room[ap:ap+n*16].hex())
new=append(room,room[ap:ap+n*16]+pack('>H6hH',0x12f,0,0,0,7,127,127,30),4);pack_into('>BB2xI',room,off,1,n+1,0x03000000|new);vr=place(b,rslot,room,grow=False)
pack_into('>2I',sc,ptr,*vr);place(b,slot,sc,grow=False);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data)
with output.open('wb')as f:
 for at in range(0,len(b.r.data),65536):
  d=b.r.data[at:at+65536]
  if any(d):f.write(d)
  else:f.seek(len(d),1)
 f.truncate(len(b.r.data))
