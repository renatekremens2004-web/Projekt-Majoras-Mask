import sys
sys.path[:0]=['/tmp/bernd','/workspace/Fortschritt-DEBUG','/workspace/scratch/dritter-bruder']
exec(open('/tmp/bernd/build.py').read().split('# Position-independent native actor.')[0])
for name,ss,pos in [('forest',1498,(-905,0,275)),('palace',1325,(-55,0,3145)),('pirates',1192,(115,55,1325)),('golf',1331,(-6445,-317,-625))]:
 r=romio.Rom(Path('/tmp/jokla2/test.z64').read_bytes());d=bytearray(r.read(ss))
 for off,op,n,ptr in headers(d,2):
  if op==6 and name=='forest':d[(ptr&0xffffff)+1]=4
  if op!=0:continue
  for j in range(n):
   at=(ptr&0xffffff)+j*16;pack_into('>3h',d,at+2,*pos);pack_into('>h',d,at+10,23040);pack_into('>H',d,at+14,0xbff)
 old=r.entries[ss];enc=encode(bytes(d));enc=enc.ljust((len(enc)+15)&~15,b'\0')
 if old[3]and len(enc)<=old[3]-old[2]:
  r.data[old[2]:old[3]]=enc.ljust(old[3]-old[2],b'\0');r.entries[ss]=(old[0],old[1],old[2],old[2]+len(enc));pack_into('>4I',r.data,romio.DMA_OFFSET+ss*16,*r.entries[ss])
 else:place(ss,d,False)
 romio.repair_checksum(r.data);Path('/tmp/jokla2/'+name+'-spawn.z64').write_bytes(r.data)
 print(name,'native test spawn',pos,'room',4 if name=='forest'else 0)
