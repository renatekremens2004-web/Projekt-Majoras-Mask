"""Compare shipped interaction code and poses against the original-model V1."""
from pathlib import Path
from struct import unpack_from
import sys,json
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'doctor'),str(Path(__file__).resolve().parents[1]/'joko-klaas')]
from build import Builder
old,new=map(Path,sys.argv[1:3]);a=Builder((old/'test.z64').read_bytes()).r.read(1571);b=Builder((new/'test.z64').read_bytes()).r.read(1571);oa=json.loads((old/'metadata.json').read_text());ob=json.loads((new/'metadata.json').read_text())
assert a[160:oa['actor']['profile']]==b[160:ob['actor']['profile']]
def matrices(data,m):
 i=m['actor']['info'];g=i+unpack_from('>i',data,i)[0];po=unpack_from('>I',data,i+8)[0];return data[g+po:g+po+98*512]
assert matrices(a,oa)==matrices(b,ob)
assert oa['room']==ob['room']
print('PASS compiled interaction code, all 784 original mechanical/fly matrices, placement and room changes match the first source-model release exactly.')
