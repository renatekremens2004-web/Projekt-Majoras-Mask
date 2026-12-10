"""Build cumulative PAL11 Layton quest from verified Kogoro baseline and private assets."""
from pathlib import Path
import argparse,json,hashlib
from struct import unpack_from as u
import reader,quest,hat_install,native_music
from build_native import Builder,romio

def main():
 ap=argparse.ArgumentParser();ap.add_argument('baseline',type=Path);ap.add_argument('assets',type=Path);ap.add_argument('pages',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--encoded-guide-rom',type=Path);a=ap.parse_args()
 source=a.baseline.read_bytes();assert hashlib.sha256(source).hexdigest()=='11fb0e245f73349061f9d05a4b9dc1943a050d0f77caafcdb699816903f4e56b'
 b=Builder(source);report={'baseSHA256':hashlib.sha256(source).hexdigest(),'quest':quest.install(b,a.assets)}
 report['music']=native_music.install(b,(a.assets/'music/Spider-Dance-MM.aseq').read_bytes())
 report['hat']=hat_install.install(b,a.assets/'hat/unpacked',(a.assets/'hat.bin').read_bytes(),a.assets/'hat-icon.png')
 if a.encoded_guide_rom:
  # Optional test-build cache; every page is checked against its raster source.
  old=Builder(a.encoded_guide_rom.read_bytes());p=old.r.read(56);at=p.find(bytes.fromhex('0000008d'))
  while at>=0 and u('>II',p,at+12)!=(8,10):at=p.find(bytes.fromhex('0000008d'),at+4)
  assert at>=0;ranges=iter([u('>2I',p,at+24+j*8)for j in range(141)])
  def page(b,raw):
   address,size=next(ranges);data=bytes(old.r.data[address:address+size]);assert bytes(romio.decode_yaz0(data))==raw
   b.r.data[address:address+size]=data;b.r.entries.append((0,0,address,address+size));return address,size
  reader.add_page=page
 report['guide']=reader.install(b,a.pages,a.assets/'book.o');reader.place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data)
 a.output.mkdir(parents=True,exist_ok=True);target=bytes(b.r.data);(a.output/'test.z64').write_bytes(target);report['targetSHA256']=hashlib.sha256(target).hexdigest();report['romBytes']=len(target);(a.output/'build.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
if __name__=='__main__':main()
