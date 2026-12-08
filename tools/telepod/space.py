"""Join verified-zero gaps by relocating ordinary DMA payloads byte-for-byte.
Virtual addresses stay fixed. Unknown nonzero data is never erased.
"""
import re

def make_room(builder,need):
 r=builder.r;ranges=sorted((e[2],e[3]or e[2]+e[1]-e[0],j)for j,e in enumerate(r.entries)if e[2]not in(0,0xffffffff));gaps=[]
 for left,right in zip(ranges,ranges[1:]+[(len(r.data),len(r.data),-1)]):
  a=left[1];b=right[0]
  if b-a<32:continue
  for m in re.finditer(b'\x00{16,}',r.data[a:b]):
   start=(a+m.start()+15)&~15;end=a+m.end()
   if end>start:gaps.append((start,end))
 choices=[]
 for k in range(1,len(ranges)-1):
  lo=ranges[k-1][1];files=[];last=lo
  for q in range(k,min(k+10,len(ranges)-1)):
   a,b,slot=ranges[q]
   if not 59<=slot<1172 or any(r.data[last:a]):break
   files.append((a,b,slot));last=b;hi=ranges[q+1][0]
   if any(r.data[last:hi]):break
   if hi-lo<need+32:continue
   pool=[[a,b]for a,b in gaps if b<=lo or a>=hi];plan=[]
   for aa,bb,j in sorted(files,key=lambda v:v[1]-v[0],reverse=True):
    fit=[(b-a,i)for i,(a,b)in enumerate(pool)if b-a>=bb-aa+16]
    if not fit:break
    _,i=min(fit);dst=pool[i][0];plan.append((aa,bb,j,dst));pool[i][0]=(dst+bb-aa+15)&~15
   else:choices.append((sum(b-a for a,b,j in files),len(files),lo,hi,plan))
   break
 assert choices,('No conservative ordinary-DMA relocation plan found',need)
 _,_,lo,hi,plan=min(choices);result=[]
 for a,b,slot,dst in plan:
  old=r.entries[slot];before=r.read(slot);stored=bytes(r.data[a:b]);assert not any(r.data[dst:dst+len(stored)])
  r.data[dst:dst+len(stored)]=stored;r.data[a:b]=bytes(b-a)
  builder.entry(slot,(*old[:2],dst,dst+len(stored)if old[3]else 0));assert r.read(slot)==before
  result.append({'slot':slot,'oldPhysical':a,'newPhysical':dst,'storedBytes':len(stored)})
 assert not any(r.data[lo:hi])
 return {'files':result,'freedVerifiedZeroSpan':[lo,hi]}
