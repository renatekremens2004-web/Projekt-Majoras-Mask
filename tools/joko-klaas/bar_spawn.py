import sys
sys.path[:0]=['/tmp/bernd','/workspace/Fortschritt-DEBUG','/workspace/scratch/dritter-bruder']
exec(open('/tmp/bernd/build.py').read().split('# Position-independent native actor.')[0])
r=romio.Rom(Path('/tmp/jokla/test.z64').read_bytes());d=bytearray(r.read(1194))
for off,op,n,ptr in headers(d,2):
 if op!=0:continue
 at=ptr&0xffffff
 for i in range(n):
  pack_into('>3h',d,at+i*16+2,-45,-8,130);pack_into('>h',d,at+i*16+10,23040);pack_into('>H',d,at+i*16+14,0xbff)
place(1194,d,False);romio.repair_checksum(r.data);Path('/tmp/jokla/bar-spawn.z64').write_bytes(r.data)
print('Test-only native idle spawn on lower floor; shipping ROM unchanged.')
