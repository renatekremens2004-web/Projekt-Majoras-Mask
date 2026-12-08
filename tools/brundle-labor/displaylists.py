"""Read original F3DZEX2 display lists and decode their original textures."""
from pathlib import Path
from struct import unpack_from
import hashlib
from PIL import Image

def rgba16(c):
    return ((c>>11)*255//31,((c>>6)&31)*255//31,((c>>1)&31)*255//31,255 if c&1 else 0)

class Decoder:
    def __init__(self, segments, output, face_filter=None):
        self.segments=segments; self.output=Path(output); self.output.mkdir(parents=True,exist_ok=True)
        self.face_filter=face_filter
        self.cache={};self.tiles={};self.loads={};self.palette=None
        self.image=None;self.active_tile=0;self.primitive=(1,1,1,1);self.geometry=0x20000
        self.scale=(1,1);self.faces=[];self.materials={};self.sources=[]

    def at(self,ptr):
        return self.segments[ptr>>24],ptr&0xffffff

    def material(self):
        tile=self.tiles[self.active_tile]
        load=self.loads[tile['tmem']]
        fmt,siz=tile['fmt'],tile['siz'];width,height=tile['width'],tile['height']
        ptr=load['ptr']
        key=(ptr,fmt,siz,width,height,self.palette if fmt==2 else None,tile.get('palette',0),tile['cms'],tile['cmt'],self.primitive)
        tag=hashlib.sha256(repr(key).encode()).hexdigest()[:10]
        name=f'tex_{ptr:08X}_{tag}'
        if name not in self.materials:
            data,off=self.at(ptr);count=width*height
            pixels=[]
            for i in range(count):
                if siz==0:v=(data[off+i//2]>>(4 if i%2==0 else 0))&15
                elif siz==1:v=data[off+i]
                elif siz==2:v=unpack_from('>H',data,off+i*2)[0]
                else:v=unpack_from('>I',data,off+i*4)[0]
                if fmt==0 and siz==2:color=rgba16(v)
                elif fmt==0 and siz==3:color=(v>>24,(v>>16)&255,(v>>8)&255,v&255)
                elif fmt==2:
                    pal,base=self.at(self.palette)
                    index=v+(tile['palette']*16 if siz==0 else 0)
                    color=rgba16(unpack_from('>H',pal,base+index*2)[0])
                elif fmt==4:
                    gray=v*17 if siz==0 else v;color=(gray,gray,gray,255)
                elif fmt==3 and siz==2:color=(v>>8,)*3+(v&255,)
                elif fmt==3 and siz==1:color=((v>>4)*17,)*3+((v&15)*17,)
                elif fmt==3 and siz==0:color=((v>>1)*255//7,)*3+(255 if v&1 else 0,)
                else:raise ValueError(('Unsupported original texture',fmt,siz,hex(ptr)))
                pixels.append(color)
            image=Image.new('RGBA',(width,height));image.putdata(pixels);image.save(self.output/(name+'.png'))
            self.materials[name]={'texture':name+'.png','source_address':ptr,'format':fmt,'size_bits':4<<siz,'width':width,'height':height,'palette':self.palette if fmt==2 else None,'cms':tile['cms'],'cmt':tile['cmt'],'tint':self.primitive}
        return name,tile

    def tri(self,indices,source):
        if self.face_filter is not None and not self.face_filter([self.cache[i]['position']for i in indices]):
            return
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
        data,pc=self.at(ptr)
        for off in range(pc,len(data)-7,8):
            a,b=unpack_from('>2I',data,off);op=a>>24;source=(ptr&0xff000000)|off
            if op==0xdf:return
            if op==0xde:
                self.run(b,depth+1)
                if a>>16&255:return
            elif op==1:
                n=(a>>12)&255;first=((a&0xfff)>>1)-n;d,start=self.at(b)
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
