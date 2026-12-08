"""Extract the existing inn bed and table, gathering their split draw groups."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/joko-klaas'),str(ROOT/'tools/telepod')]
import romio
from room import mesh_lists
from displaylists import Decoder
ap=argparse.ArgumentParser();ap.add_argument('rom',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
raw=args.rom.read_bytes();assert hashlib.sha256(raw).hexdigest()=='f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'
romio.DMA_OFFSET=0x1a8d0;r=romio.Rom(raw);scene,room,bank=[bytes(r.read(i))for i in [1487,1491,1131]]
items={}
for tag,lo,hi in [('Bett',[-591,210,278],[-519,246,390]),('Tisch',[-500,210,164],[-439,244,240])]:
    predicate=lambda ps:bool(np.all(np.array(ps)>=lo)and np.all(np.array(ps)<=hi))
    dec=Decoder({2:scene,3:room,6:bank},args.output,predicate)
    for row in mesh_lists(room):
        for ptr in row[-2:]:
            if ptr:dec.run(ptr)
    if tag=='Tisch':dec.faces=[f for f in dec.faces if dec.materials[f['material']]['source_address']!=0x0200e2a0]
    materials={f['material']:dec.materials[f['material']]for f in dec.faces}
    ps=np.array([v['position']for f in dec.faces for v in f['vertices']]);bounds=[ps.min(0).tolist(),ps.max(0).tolist()]
    items[tag]={'faces':dec.faces,'materials':materials,'bounds':bounds,'source_scene_dma':1487,'source_room_dma':1491,'source_region_texture_dma':1131}
    print(tag,len(dec.faces),bounds)
result={'items':items,'source_rom_sha256':hashlib.sha256(raw).hexdigest(),'source_scene_sha256':hashlib.sha256(scene).hexdigest(),'source_room_sha256':hashlib.sha256(room).hexdigest(),'source_region_textures_sha256':hashlib.sha256(bank).hexdigest(),'new_geometry':False}
(args.output/'furniture.json').write_text(json.dumps(result,indent=2)+'\n')
