from struct import pack
from collections import defaultdict,deque
def encode(data):
 out=bytearray(b'Yaz0'+pack('>I',len(data))+bytes(8));pos=0;matches=defaultdict(deque)
 while pos<len(data):
  control=len(out);out.append(0);mask=0
  for bit in range(7,-1,-1):
   if pos>=len(data):break
   key=data[pos:pos+3];q=matches[key]
   while q and pos-q[0]>4096:q.popleft()
   length=0;back=0
   for start in list(q)[-80:][::-1]:
    n=3
    while n<min(273,len(data)-pos)and data[start+n]==data[pos+n]:n+=1
    if n>length:length=n;back=pos-start-1
    if n==273:break
   if length>=3:
    if length>=18:out.extend((back>>8,back&255,length-18))
    else:out.extend((((length-2)<<4)|(back>>8),back&255))
   else:length=1;mask|=1<<bit;out.append(data[pos])
   for off in range(length):matches[data[pos+off:pos+off+3]].append(pos+off)
   pos+=length
  out[control]=mask
 return bytes(out)
