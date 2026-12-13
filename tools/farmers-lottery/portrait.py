"""Update the existing farmer portrait with the original Mario Party Wario head."""
from pathlib import Path
from struct import pack,unpack_from as u
from PIL import Image
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,romio
from reader import place
from hat_install import replace_yar
src,picture,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);b=Builder(src.read_bytes());im=Image.open(picture).convert('RGBA');assert im.size==(32,32);raw=pack('>1024H',*[(r>>3)<<11|(g>>3)<<6|(bl>>3)<<1|(a>=128)for r,g,bl,a in im.getdata()]);old=bytes(b.r.read(30));archive=replace_yar(old,16,raw)
head=u('>I',archive)[0];n=head//4-1;offsets=[0]+list(u('>'+str(n)+'I',archive,4));previous=[0]+list(u('>'+str(n)+'I',old,4))
for j in range(n):
 a=romio.decode_yaz0(archive[head+offsets[j]:head+offsets[j+1]]);before=romio.decode_yaz0(old[head+previous[j]:head+previous[j+1]]);assert a==(raw if j==16 else before)
place(b,30,archive,grow=False,compress=False);romio.repair_checksum(b.r.data);(out/'final.z64').write_bytes(b.r.data);report={'archiveSlot':30,'portraitIndex':16,'nativeSize':[32,32],'otherArchiveFilesPreserved':n-1,'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest()};(out/'build.json').write_text(json.dumps(report,indent=2));print(report)
