"""Yaz0 with one-byte lazy matching; preserves decoded bytes exactly."""
from struct import pack
from collections import defaultdict,deque

def encode(data):
 out=bytearray(b'Yaz0'+pack('>I',len(data))+bytes(8));pos=0;matches=defaultdict(deque)
 def best(at):
  q=matches[data[at:at+3]]
  while q and at-q[0]>4096:q.popleft()
  length=0;back=0
  for start in list(q)[-120:][::-1]:
   n=3
   while n<min(273,len(data)-at)and data[start+n]==data[at+n]:n+=1
   if n>length:length=n;back=at-start-1
   if n==273:break
  return length,back
 while pos<len(data):
  control=len(out);out.append(0);mask=0
  for bit in range(7,-1,-1):
   if pos>=len(data):break
   length,back=best(pos)
   if length>=3 and pos+1<len(data) and best(pos+1)[0]>length+1:length=0
   if length>=3:
    if length>=18:out.extend((back>>8,back&255,length-18))
    else:out.extend((((length-2)<<4)|(back>>8),back&255))
   else:length=1;mask|=1<<bit;out.append(data[pos])
   for off in range(length):matches[data[pos+off:pos+off+3]].append(pos+off)
   pos+=length
  out[control]=mask
 return bytes(out)
