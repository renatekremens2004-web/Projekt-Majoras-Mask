"""Reuse the original floor from the already supplied MM Curiosity Shop room."""
import argparse,hashlib,json,sys
from pathlib import Path
from struct import unpack_from
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/joko-klaas'))
import romio
from displaylists import Decoder

ap=argparse.ArgumentParser();ap.add_argument('rom',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
data=args.rom.read_bytes();assert hashlib.sha256(data).hexdigest()=='f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'
romio.DMA_OFFSET=0x1a8d0;r=romio.Rom(data);scene,room=bytes(r.read(1172)),bytes(r.read(1173))
floor_filter=lambda ps:all(p[1]==0 and -48<=p[2]<=240 for p in ps)
dec=Decoder({2:scene,3:room},args.output,floor_filter);dec.run(0x03000ac0)
assert len(dec.faces)==12
for f in dec.faces:
    for v in f['vertices']:
        assert v['source_address']>>24==3
        assert tuple(v['position'])==unpack_from('>3h',room,v['source_address']&0xffffff)
result={'faces':dec.faces,'materials':dec.materials,'source':'Existing supplied MM PAL Rev1, scene DMA1172 / room DMA1173, root DL03000AC0','source_rom_sha256':hashlib.sha256(data).hexdigest(),'source_scene_sha256':hashlib.sha256(scene).hexdigest(),'source_room_sha256':hashlib.sha256(room).hexdigest(),'original_vertices_verified':True}
(args.output/'floor.json').write_text(json.dumps(result,indent=2)+'\n')
print('ORIGINAL_FLOOR_EXTRACTED',len(dec.faces))
