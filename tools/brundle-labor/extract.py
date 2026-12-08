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

def rgba16(c):
    return ((c>>11)*255//31,((c>>6)&31)*255//31,((c>>1)&31)*255//31,255 if c&1 else 0)

class Decoder:
    def __init__(self):
        self.cache={};self.tiles={};self.loads={};self.palette=None
        self.image=None;self.active_tile=0;self.primitive=(1,1,1,1);self.geometry=0x20000
        self.scale=(1,1);self.faces=[];self.materials={};self.sources=[]

    def material(self):
        tile=self.tiles[self.active_tile]
        load=self.loads[tile['tmem']]
        fmt,siz=tile['fmt'],tile['siz'];width,height=tile['width'],tile['height']
        ptr=load['ptr']
        key=(ptr,fmt,siz,width,height,self.palette if fmt==2 else None,tile.get('palette',0),tile['cms'],tile['cmt'],self.primitive)
        tag=hashlib.sha256(repr(key).encode()).hexdigest()[:10]
        name=f'tex_{ptr:08X}_{tag}'
        if name not in self.materials:
            data,off=at(ptr);count=width*height
            pixels=[]
            for i in range(count):
                if siz==0:v=(data[off+i//2]>>(4 if i%2==0 else 0))&15
                elif siz==1:v=data[off+i]
                elif siz==2:v=unpack_from('>H',data,off+i*2)[0]
                else:v=unpack_from('>I',data,off+i*4)[0]
                if fmt==0 and siz==2:color=rgba16(v)
                elif fmt==0 and siz==3:color=(v>>24,(v>>16)&255,(v>>8)&255,v&255)
                elif fmt==2:
                    pal,base=at(self.palette)
                    index=v+(tile['palette']*16 if siz==0 else 0)
                    color=rgba16(unpack_from('>H',pal,base+index*2)[0])
                elif fmt==4:
                    gray=v*17 if siz==0 else v;color=(gray,gray,gray,255)
                elif fmt==3 and siz==2:color=(v>>8,)*3+(v&255,)
                elif fmt==3 and siz==1:color=((v>>4)*17,)*3+((v&15)*17,)
                elif fmt==3 and siz==0:color=((v>>1)*255//7,)*3+(255 if v&1 else 0,)
                else:raise ValueError(('Unsupported original texture',fmt,siz,hex(ptr)))
                pixels.append(color)
            image=Image.new('RGBA',(width,height));image.putdata(pixels);image.save(args.output/(name+'.png'))
            self.materials[name]={'texture':name+'.png','source_address':ptr,'format':fmt,'size_bits':4<<siz,'width':width,'height':height,'palette':self.palette if fmt==2 else None,'cms':tile['cms'],'cmt':tile['cmt'],'tint':self.primitive}
        return name,tile

    def tri(self,indices,source):
        name,tile=self.material();width,height=tile['width'],tile['height']
        def shifted(v,shift):return v/(1<<shift) if shift<=10 else v*(1<<(16-shift))
        vs=[]
        for i in indices:
            vertex=dict(self.cache[i]);s,t=vertex['st']
            s=shifted(s/32*self.scale[0],tile['shifts'])-tile.get('uls',0)/4
            t=shifted(t/32*self.scale[1],tile['shiftt'])-tile.get('ult',0)/4
            vertex['uv']=[s/width,1-t/height]
            vs.append(vertex)
        self.faces.append({'material':name,'vertices':vs,'source_command':source})

    def run(self,ptr,depth=0):
        if not ptr:return
        assert depth<20
        data,pc=at(ptr)
        for off in range(pc,len(data)-7,8):
            a,b=unpack_from('>2I',data,off);op=a>>24;source=(ptr&0xff000000)|off
            if op==0xdf:return
            if op==0xde:
                self.run(b,depth+1)
                if a>>16&255:return
            elif op==1:
                n=(a>>12)&255;first=((a&0xfff)>>1)-n;d,start=at(b)
                for i in range(n):
                    xyz=unpack_from('>3h',d,start+16*i);st=unpack_from('>2h',d,start+16*i+8);rgba=list(d[start+16*i+12:start+16*i+16])
                    self.cache[first+i]={'position':list(xyz),'st':list(st),'rgba_or_normal':rgba,'lighting':bool(self.geometry&0x20000),'source_address':b+16*i}
            elif op in (5,6):
                self.tri([(a>>shift&255)//2 for shift in (16,8,0)],source)
                if op==6:self.tri([(b>>shift&255)//2 for shift in (16,8,0)],source)
            elif op==0xd9:self.geometry=(self.geometry&(a&0xffffff))|b
            elif op==0xd7:self.active_tile=(a>>8)&7;self.scale=((b>>16)/65536,(b&65535)/65536)
            elif op==0xfd:self.image={'ptr':b,'fmt':a>>21&7,'siz':a>>19&3,'width':(a&4095)+1}
            elif op==0xf5:
                idx=b>>24&7
                self.tiles[idx]={'fmt':a>>21&7,'siz':a>>19&3,'tmem':a&511,'line':a>>9&511,'palette':b>>20&15,'cmt':b>>18&3,'maskt':b>>14&15,'shiftt':b>>10&15,'cms':b>>8&3,'masks':b>>4&15,'shifts':b&15,**{k:v for k,v in self.tiles.get(idx,{}).items() if k in ('width','height','uls','ult')}}
            elif op==0xf2:
                idx=b>>24&7;uls,ult=(a>>12)&4095,a&4095;lrs,lrt=(b>>12)&4095,b&4095
                self.tiles[idx].update(width=(lrs-uls)//4+1,height=(lrt-ult)//4+1,uls=uls,ult=ult)
            elif op in (0xf3,0xf4):self.loads[self.tiles[b>>24&7]['tmem']]=dict(self.image)
            elif op==0xf0:self.palette=self.image['ptr']
            elif op==0xfa:self.primitive=tuple(((b>>shift)&255)/255 for shift in (24,16,8,0))
            elif op in (0x03,0xe2,0xe3,0xe6,0xe7,0xe8,0xfc,0xe1,0x04):pass
            else:raise ValueError(('Unhandled source command',hex(source),hex(a),hex(b)))

extras=[]
extra_materials={}
for group in [9,10,12,13,14,16,17]:
    row=unpack_from('>4h2I',room,0x42c+16*group)
    dec=Decoder();dec.run(row[4]);dec.run(row[5])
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
    decoder=Decoder();decoder.run(sphere[4]);decoder.run(sphere[5])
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
            door=Decoder();door.run(0x050047a0);door.run(0x05004978)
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
