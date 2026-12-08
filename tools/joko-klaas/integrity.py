import sys,json,hashlib
from pathlib import Path
from struct import *
ROOT=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/tmp/jokla')
SOURCE=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/bernd/test.z64')
import romio
from helpers import headers
romio.DMA_OFFSET=0x1a8d0
src=SOURCE.read_bytes();dst=(ROOT/'test.z64').read_bytes();a=romio.Rom(src);b=romio.Rom(dst);m=json.loads((ROOT/'metadata.json').read_text())
for ss,rs in sorted(set((ss,rs)for ss,rs,_,_,loc in m['locations'])):
 count=sum(2 for row in m['locations']if row[1]==rs)
 x=a.read(rs);y=b.read(rs)
 old=[(n,p&0xffffff)for off,op,n,p in headers(x)if op==1];new=[(n,p&0xffffff)for off,op,n,p in headers(y)if op==1]
 assert len(old)==len(new)
 for(n,p),(nn,pp)in zip(old,new):
  assert nn==n+count and x[p:p+n*16]==y[pp:pp+n*16]
 print('Room',rs,'all native/prior actor entries preserved;',count,'added')
 # Object banks never changed.
 assert [(n,x[p&0xffffff:(p&0xffffff)+n*2])for _,op,n,p in headers(x)if op==11]==[(n,y[p&0xffffff:(p&0xffffff)+n*2])for _,op,n,p in headers(y)if op==11]
def messages(r):
 idx=r.read(46);raw=r.read(41);entries=[]
 for i in range(0,len(idx)-7,8):
  id,_,p=unpack_from('>HHI',idx,i)
  if id==65535:break
  entries.append((id,p&0xffffff))
 return {id:raw[p:entries[i+1][1]if i+1<len(entries)else len(raw)]for i,(id,p)in enumerate(entries)}
x=messages(a);y=messages(b)
# Existing IDs retain their bytes, allowing only old trailing alignment to change on final row.
for id,d in x.items():assert y[id].rstrip(b'\x00')==d.rstrip(b'\x00'),hex(id)
assert set(y)-set(x)==set(m['ids'])
print('All',len(x),'existing German message IDs byte-preserved;',len(m['ids']),'new IDs')
assert romio.apply_bps(src,(ROOT/'Build-Delta-gegen-Bernd.bps').read_bytes())==dst
print('Update BPS byte-exact. Target MD5',hashlib.md5(dst).hexdigest(),'SHA256',hashlib.sha256(dst).hexdigest())

# A speaker handoff must keep Player in the native talk state.
for text_id in m['ids']:
 assert y[text_id].rstrip(b'\x00').endswith(b'\x19\xbf'),hex(text_id)
print('All new conversation messages preserve native talk mode with EVENT (0x19).')
overlay=b.read(1568);info=m['info']
paths=[]
for j in range(6):
 ptr=info+unpack_from('>I',overlay,info+76+4*j)[0];n=unpack_from('>I',overlay,ptr)[0];body=overlay[ptr+4:ptr+4+n*16];paths.append(body)
 times=[unpack_from('>H',body,k*16)[0]for k in range(n)]
 assert all(a<c for a,c in zip(times,times[1:]))
 if j>=4:assert times[-1]==0x8000
assert paths[0]==paths[2]and paths[1]==paths[3]
print('South/East positions and times match exactly; both lobby routes end at noon.')
# No unrelated live DMA content may change when physical files are rearranged.
allowed={0,2,41,46,49,1568}|{row[k]for row in m['locations']for k in[0,1]}
unchanged=0
for slot,e in enumerate(a.entries):
 if slot in allowed or e[2]in(0xffffffff,0):continue
 ee=b.entries[slot]
 before=src[e[2]:e[3]or e[2]+e[1]-e[0]];after=dst[ee[2]:ee[3]or ee[2]+ee[1]-ee[0]]
 if e==ee and before==after:unchanged+=1;continue
 assert bytes(a.read(slot))==bytes(b.read(slot)),('unrelated DMA content changed',slot)
 unchanged+=1
assert bytes(a.read(1563))==bytes(b.read(1563))
assert b.entries[1563][3] and len(dst)==64*1024*1024
for slot in[41,46]:
 start,end=b.entries[slot][:2]
 assert all(i==slot or e[0]>=end or e[1]<=start for i,e in enumerate(b.entries)if e[2]not in(0xffffffff,0)),('virtual overlap',slot)
print('PASS:',unchanged,'unrelated DMA files preserved; compressed scene identical; 64-MiB ROM; text VROM ranges do not overlap.')
# Paired signed-immediate instructions must reconstruct the relocated German table.
code=b.read(49)
hi=lambda o:unpack_from('>H',code,o+2)[0]
lo=lambda o:unpack_from('>h',code,o+2)[0]
assert (hi(0xb2c74)<<16)+lo(0xb2ca0)==b.entries[46][0]
assert (hi(0xb2c98)<<16)+lo(0xb2c9c)==b.entries[46][1]
print('PASS: native German loader allocates and requests the complete relocated index table.')
