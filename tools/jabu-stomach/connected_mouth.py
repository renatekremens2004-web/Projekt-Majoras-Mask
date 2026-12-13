"""Scale the supplied native mouth at its throat, retaining separate opaque/water lists."""
from struct import unpack_from as u, pack_into, pack
import colorsys
from build_native import append, get_command, segment_ptr

SCALE=.65
JOINT=(0,-200,430)

def transform(v):
    shifted=(v[0],v[1]+120,v[2]+1557)
    return tuple(round(c+(p-c)*SCALE) for c,p in zip(JOINT,shifted))

def palette(raw, stage=0, exposure=1):
    out=bytearray(raw)
    for at in range(0,len(out),2):
        value=u('>H',out,at)[0]
        r,g,b=[((value>>s)&31)/31 for s in (11,6,1)]
        h,s,v=colorsys.rgb_to_hsv(r,g,b)
        # Tint the entire flesh palette, including the old green/blue veins.
        # A red-only selector leaves garish green islands on the same tissue.
        if s>.12 and v>.05:
            hue=.985 if stage<2 else .625
            saturation=min(.64,max(.18,s*(.63 if stage<2 else .52)))
            value_scale=(.77,.62,.62)[stage]
            r,g,b=colorsys.hsv_to_rgb(hue,saturation,v*value_scale)
        elif v>.15:
            r=g=b=v*(.86 if stage==0 else .70)
        pack_into('>H',out,at,(round(r*31*exposure)<<11)|(round(g*31*exposure)<<6)|(round(b*31*exposure)<<1)|(value&1))
    return out

def restore(room, original_room, original_scene):
    offset=append(room,original_room,16)
    visited,vertices=set(),set();textures={}
    def texture(pointer):
        if pointer not in textures:
            start=pointer&0xffffff;size=512 if start in (0x139d0,0x13bd8) else 1024
            raw=original_scene[start:start+size];assert len(raw)==size
            if start==0x13bd8:raw=palette(raw,exposure=.82)
            elif start==0x139d0:
                raw=bytearray(raw)
                for at in range(0,len(raw),2):
                    value=u('>H',raw,at)[0]
                    rgb=[((value>>q)&31)/31 for q in (11,6,1)]
                    luminance=sum(c*w for c,w in zip(rgb,(.30,.59,.11)))
                    rr,gg,bb=[round(min(1,luminance*c)*31)for c in(.67,.79,.87)]
                    pack_into('>H',raw,at,(rr<<11)|(gg<<6)|(bb<<1)|(value&1))
            textures[pointer]=segment_ptr(3,append(room,raw,16))
        return textures[pointer]
    def walk(pointer):
        at=pointer&0xffffff
        while at not in visited:
            visited.add(at);first,second=u('>2I',original_room,at);op=first>>24
            if op==1:vertices.update(range(second&0xffffff,(second&0xffffff)+((first>>12)&255)*16,16))
            if op==0xde:walk(second)
            if op==0xfd and second>>24==2:pack_into('>I',room,offset+at+4,texture(second))
            if op in (1,0xfd,0xde,0xda) and second>>24==3:pack_into('>I',room,offset+at+4,second+offset)
            if op==0xdf or op==0xde and first&0x10000:break
            at+=8
    for root in (0x03002cd8,0x03004060):walk(root)
    for at in vertices:
        x,y,z=u('>3h',original_room,at)
        pack_into('>3h',room,offset+at,*transform((x,y,z)))
        if z==-1127 and original_room[at+15]==255:room[offset+at+12:offset+at+15]=bytes((166,)*3)
    # Keep the original mouth water in POLY_XLU. It used to be called from POLY_OPA.
    opaque=0x03002cd8+offset;water=0x03004060+offset
    _,_,header=get_command(original_scene,0,3)
    vc,vp,pc,pp=u('>H2xIH2xI',original_scene,header+12)
    vs=[u('>3h',original_scene,(vp&0xffffff)+i*6)for i in range(vc)]
    faces=[]
    for i in range(pc):
        poly=u('>4H4h',original_scene,(pp&0xffffff)+i*16)
        points=[vs[j&8191]for j in poly[1:4]]
        if all(v[2]>=-1127 for v in points)and not all(v[2]==-1127 for v in points):
            kind=2 if all(v[2]>=336 for v in points)and poly[5]>0 else 0
            faces.append((kind,[transform(v)for v in points]))
    return opaque,water,faces,textures
