"""Preserve the supplied squid's transparent tentacle gaps in a 64x64 CI4 tile."""
from struct import pack
from PIL import Image
from build_native import append,segment_ptr
from helpers import batches,tri_bits

def model(room,source,texture):
    im=Image.open(texture).convert('RGBA').resize((64,64),Image.Resampling.NEAREST)
    rgb=im.convert('RGB');quant=rgb.quantize(colors=15,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    palette=quant.getpalette();palette+=([0]*max(0,45-len(palette)));indices=list(quant.getdata());alpha=list(im.getchannel('A').getdata())
    idx=[0 if a<128 else p+1 for p,a in zip(indices,alpha)]
    tex=segment_ptr(3,append(room,bytes((idx[j]<<4)|idx[j+1]for j in range(0,len(idx),2)),16))
    pal=[0]
    for i in range(15):
        r,g,b=palette[i*3:i*3+3];pal.append(((r>>3)<<11)|((g>>3)<<6)|((b>>3)<<1)|1)
    paletteptr=segment_ptr(3,append(room,pack('>16H',*pal),16))
    calls=[(0xe7000000,0),(0xe3001001,0x8000),(0xd9000000,0x00200405),(0xd7000002,0xffffffff),
           (0xfd500000,tex),(0xf5500000,0x07000000),(0xe6000000,0),(0xf3000000,0x073ff200),
           (0xe7000000,0),(0xf5400800,0x00018060),(0xf2000000,0x000fc0fc),
           (0xfd100000,paletteptr),(0xe8000000,0),(0xf5000100,0x07000000),
           (0xe6000000,0),(0xf0000000,0x0703c000),(0xe7000000,0),
           (0xfc121824,0xff33ffff),(0xe200001c,0x00553078),(0xe2001e01,1),(0xf9000000,0x00000080)]
    tris=[[(*v[:3],0,v[3]*2,v[4]*2,*v[5:8],255)for v in tr]for _,tr in source['faces']]
    for vertices,tt in batches(tris):
        ptr=segment_ptr(3,append(room,b''.join(pack('>3hH2h4B',*v)for v in vertices),16))
        calls.append((0x01000000|(len(vertices)<<12)|(len(vertices)<<1),ptr))
        for j in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[j]),tri_bits(*tt[j+1]))if j+1<len(tt)else(0x05000000|tri_bits(*tt[j]),0))
    calls.extend([(0xe7000000,0),(0xe2001e01,0),(0xdf000000,0)])
    return segment_ptr(3,append(room,b''.join(pack('>2I',*v)for v in calls),8))
