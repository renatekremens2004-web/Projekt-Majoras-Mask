"""Extract original Kakariko house geometry/textures from the supplied OoT PAL ROM."""
import argparse
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import math
from struct import unpack_from
import sys

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/joko-klaas'))
from romio import Rom

ap=argparse.ArgumentParser()
ap.add_argument('rom',type=Path)
ap.add_argument('output',type=Path)
args=ap.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
raw=args.rom.read_bytes()
assert hashlib.md5(raw).hexdigest()=='e040de91a74b61e3201db0e2323f768a','Expected supplied OoT Europe PAL 1.0'
rom=Rom(raw)
scene,room,field=[bytes(rom.read(i)) for i in (1028,1029,500)]
segments={2:scene,3:room,5:field,8:scene[0x15b70:]}

def at(ptr):
    return segments[ptr>>24],ptr&0xffffff

from displaylists import Decoder

extras=[]
extra_materials={}
for group in [9,10,12,13,14,16,17]:
    row=unpack_from('>4h2I',room,0x42c+16*group)
    dec=Decoder(segments,args.output);dec.run(row[4]);dec.run(row[5])
    extra_materials.update(dec.materials)
    for face in dec.faces:
        face['source_group']=group
        extras.append(face)
groups=[]
door_records=[unpack_from('>4bH4hH',scene,0x190+i*16) for i in range(9)]
col_header=None
for off in range(0,0x70,8):
    cmd,_,ptr=unpack_from('>BB2xI',scene,off)
    if cmd==3:col_header=ptr&0xffffff
assert col_header is not None
vcount,vptr,pcount,pptr,surfaces=unpack_from('>H2xIH2xII',scene,col_header+12)
col_vertices=[unpack_from('>3h',scene,(vptr&0xffffff)+6*i)for i in range(vcount)]
col_polys=[unpack_from('>4H4h',scene,(pptr&0xffffff)+16*i)for i in range(pcount)]
for group in range(3,9):
    sphere=unpack_from('>4h2I',room,0x42c+16*group)
    decoder=Decoder(segments,args.output);decoder.run(sphere[4]);decoder.run(sphere[5])
    points=np.array([v['position'] for f in decoder.faces for v in f['vertices']]);lo,hi=points.min(0),points.max(0)
    selected=[]
    for face in extras:
        coords=np.array([v['position'] for v in face['vertices']])
        if np.all(coords>=lo-np.array([30,0,30])) and np.all(coords<=hi+np.array([30,50,30])) and np.min(coords[:,1])>=lo[1]+(hi[1]-lo[1])*.60:
            selected.append(face)
    decoder.faces.extend(selected)
    decoder.materials.update({f['material']:extra_materials[f['material']]for f in selected})
    doors=[]
    for rec in door_records:
        pos=np.array(rec[5:8])
        if np.all(pos>=lo-1)&np.all(pos<=hi+1) and abs(pos[1]-lo[1])<2:
            door=Decoder(segments,args.output);door.run(0x050047a0);door.run(0x05004978)
            unique=[];seen=set();original_draws=len(door.faces)
            for f in door.faces:
                key=(f['material'],tuple(sorted((tuple(v['position']),tuple(v['uv']))for v in f['vertices'])))
                if key not in seen:seen.add(key);unique.append(f)
            door.faces=unique
            angle=rec[8]*math.pi/32768;s,c=math.sin(angle),math.cos(angle)
            outward=np.array([s,0,c]);offsets=[]
            for f in decoder.faces:
                tri=np.array([v['position']for v in f['vertices']]);normal=np.cross(tri[1]-tri[0],tri[2]-tri[0]);denom=np.dot(normal,outward)
                if np.linalg.norm(normal)>0 and abs(normal[1])<1e-5 and abs(denom)>.98*np.linalg.norm(normal):
                    distance=float(np.dot(normal,tri[0]-pos)/denom)
                    if abs(distance)<35:offsets.append(distance)
            mount_shift=min(offsets,key=abs) if offsets else 0
            mounted=pos+outward*mount_shift
            # Source door coordinates use X for width and Z for height. Center
            # its original 60-unit panel on the source transition actor.
            for f in door.faces:
                for v in f['vertices']:
                    x,y,z=v['position'];x,z,depth=x*.01-27,z*.01,-y*.01
                    v['position']=[float(mounted[0]+c*x+s*depth),float(mounted[1]+z),float(mounted[2]-s*x+c*depth)]
            doors.append({'position':mounted.tolist(),'source_actor_position':pos.tolist(),'mount_shift_native':mount_shift,'yaw':rec[8],'faces':door.faces,'materials':door.materials,'native_actor_record':list(rec),'duplicate_shared_frame_draws_removed':original_draws-len(unique),'source_display_lists':[0x050047a0,0x05004978]})
    collision=[]
    for i,poly in enumerate(col_polys):
        points=np.array([col_vertices[j&0x1fff]for j in poly[1:4]])
        if np.all(points>=lo-2) and np.all(points<=hi+np.array([2,50,2])):
            collision.append({'source_polygon_index':i,'source_words':list(poly),'vertices':points.tolist(),'surface_words':list(unpack_from('>2I',scene,(surfaces&0xffffff)+poly[0]*8))})
    groups.append({'group':group,'sphere':list(sphere),'bounds':[lo.tolist(),hi.tolist()],'origin':[(lo[0]+hi[0])/2,float(lo[1]),(lo[2]+hi[2])/2],'faces':decoder.faces,'materials':decoder.materials,'doors':doors,'collision':collision})
(args.output/'houses.json').write_text(json.dumps(groups,separators=(',',':')))
manifest={'source_rom_sha256':hashlib.sha256(raw).hexdigest(),'source_rom_md5':hashlib.md5(raw).hexdigest(),'source_files':{name:{'dma_index':idx,'vrom':list(rom.entries[idx][:2]),'sha256':hashlib.sha256(bytes(rom.read(idx))).hexdigest()} for name,idx in [('spot01_scene',1028),('spot01_room_0',1029),('gameplay_field_keep',500)]},'houses':[{'group':g['group'],'triangles':len(g['faces']),'doors':len(g['doors'])}for g in groups],'generated_replacement_assets':False}
(args.output/'provenance.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
