"""One watertight, breathing three-chamber interior using the supplied OoT/MM textures.

Usage: connected_build.py BASE ACTOR.o INPUT_DIRECTORY OUTPUT
No music/sample bank is rebuilt; every pre-existing quest and message except 2F80 is retained.
"""
from pathlib import Path
import sys,struct,json,math,re,hashlib,copy
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'jabu-stomach'),str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,append,command,segment_ptr,get_command,model,Collision,new_collision,write_scene,romio
from reader import place
from build import object_text
from original_room import write_matrix
from organic_profiles import oval
from connected_mouth import restore,palette,transform
from helpers import batches,tri_bits
from quest_dialogue import encode
from build_quest import write_core_and_bank

src,obj,P,out=map(Path,sys.argv[1:]);b=Builder(src.read_bytes())
source=(P/'oot-scene.bin').read_bytes();native=(P/'oot-room9.bin').read_bytes()
oldmouth=(P/'mouth-room.bin').read_bytes();mouthscene=(P/'mouth-scene.bin').read_bytes()
room=bytearray(0x100);faces=[];stats={}
identity=segment_ptr(3,append(room,write_matrix([[int(i==j)for j in range(4)]for i in range(4)]),16))
mouth,oldwater,mouthfaces,textures=restore(room,oldmouth,mouthscene);faces+=mouthfaces
skintex=segment_ptr(3,append(room,native[0x3868:0x3c68],16))
rawpal=source[0x13bd8:0x13dd8]
anchorpal=[palette(rawpal,k)for k in range(3)]
palettes=[]
for j in range(17):
    a=min(1,j//8);f=(j-a*8)/8;data=bytearray(512)
    for off in range(0,512,2):
        x,y=struct.unpack_from('>H',anchorpal[a],off)[0],struct.unpack_from('>H',anchorpal[a+1],off)[0]
        col=[round(((x>>q)&31)*(1-f)+((y>>q)&31)*f)for q in (11,6,1)]
        struct.pack_into('>H',data,off,(col[0]<<11)|(col[1]<<6)|(col[2]<<1)|(x&1))
    palettes.append(segment_ptr(3,append(room,data,16)))

def material(k):
    calls=[]
    for at in range(0x6e0,0x790,8):
        a,z=struct.unpack_from('>2I',native,at)
        if a>>24==0xfd:z=skintex if z>>24==3 else palettes[k]
        if a==0xe200001c:z=0x00552078
        if a>>24==0xfc:a,z=0xfc121824,0xff33ffff
        calls.append((a,z))
    calls.extend([(0xd9000000,0x00a00005),(0xe3000a01,0)])
    return calls

# Longitudinal envelopes follow the supplied Boomerang room: broad low belly,
# round ceiling and a narrowed throat. All sections share exactly the same rings.
# z, floor, half-width, half-height. Constant-height floors preserve all actors.
controls=[(430,-200,52,56),(350,-228,54,60),(250,-269,57,65),(150,-308,76,74),
 (70,-320,112,82),(20,-320,160,119),(-60,-320,191,144),(-140,-320,188,144),
 (-220,-320,164,132),(-280,-320,112,111),(-340,-323,65,75),(-420,-332,53,66),
 (-500,-345,56,69),(-560,-356,78,82),(-590,-360,112,82),(-640,-360,160,119),
 (-720,-360,191,144),(-800,-360,188,144),(-880,-360,164,132),(-940,-360,112,111),
 (-1000,-363,65,75),(-1080,-372,53,66),(-1160,-385,56,69),(-1220,-396,78,82),
 (-1250,-400,112,82),(-1300,-400,160,119),(-1380,-400,191,144),(-1460,-400,188,144),
 (-1540,-400,164,132),(-1600,-400,104,102),(-1640,-390,54,65),(-1670,-360,5,8)]
sections=[]
for a,c in zip(controls,controls[1:]):
    steps=max(2,math.ceil((a[0]-c[0])/24))
    for j in range(steps):
        f=j/steps;s=f*f*(3-2*f)
        sections.append(tuple(a[k]+(c[k]-a[k])*(f if k==0 else s)for k in range(4)))
sections.append(controls[-1])
# The mouth throat has an eight-corner native opening. Resample its exact edge,
# then blend continuously into the chamber envelope without any covering plane.
corners=[(-39,-200),(-52,-187),(-52,-122),(-26,-96),(26,-96),(52,-122),(52,-187),(39,-200)]
mouthring=[(a[0]+(c[0]-a[0])*f,a[1]+(c[1]-a[1])*f)for a,c in zip(corners,corners[1:]+corners[:1])for f in(0,.25,.5,.75)]
def rounded_section(floor,rx,ry):
    height=2*ry-8;radius=height/1.72;cut=math.asin(.72)
    arc=[(rx*math.cos(t),floor+radius*.72+radius*math.sin(t))for t in [math.pi+cut-j*(math.pi+2*cut)/28 for j in range(29)]]
    arc[0]=(arc[0][0],floor);arc[-1]=(arc[-1][0],floor)
    return arc+[tuple((1-t)*a+t*c for a,c in zip(arc[-1],arc[0]))for t in(.25,.5,.75)]
rings=[]
for z,floor,rx,ry in sections:
    ring=rounded_section(floor,rx,ry)
    if z>350:
        f=(430-z)/80;s=f*f*(3-2*f)
        ring=[(a[0]*(1-s)+c[0]*s,a[1]*(1-s)+c[1]*s)for a,c in zip(mouthring,ring)]
    # Low-amplitude asymmetry stays zero at the walking chord and mouth joint.
    skew=math.sin((430-z)/175)*min(1,(430-z)/120)
    points=[]
    for x,y in ring:
        height=max(0,min(1,(y-floor)/75))
        points.append((round(x+skew*3*height),round(y),round(z)))
    rings.append(points)

triangles=[[]for _ in range(17)];watertri=[]
def vv(p,j,floor,u=None):
    x,y,z=p
    # The complete floor remains static. Only the walls/ceiling breathe.
    weight=round(255*min(1,max(0,(y-floor-10)/75))*min(1,max(0,(430-z)/90)))
    shade=round(164+25*min(1,max(0,(y-floor)/100))+6*math.cos(j*2*math.pi/32))
    return (x,y,z,weight,round(j*4096/32 if u is None else u),round((z+1670)*6),shade,shade,shade,255)
ring_u=[]
for ring in rings:
    lengths=[0]
    for a,c in zip(ring,ring[1:]+ring[:1]):lengths.append(lengths[-1]+math.dist(a,c))
    ring_u.append([n*4096/lengths[-1]for n in lengths])
for i,(aa,cc)in enumerate(zip(rings,rings[1:])):
    z=(sections[i][0]+sections[i+1][0])/2
    k=round(8*max(0,min(1,(-280-z)/310))+8*max(0,min(1,(-940-z)/310)))
    for j in range(32):
        jj=(j+1)%32
        vertices=[vv(aa[j],j,sections[i][1],ring_u[i][j]),vv(cc[j],j,sections[i+1][1],ring_u[i+1][j]),vv(cc[jj],j+1,sections[i+1][1],ring_u[i+1][j+1]),vv(aa[jj],j+1,sections[i][1],ring_u[i][j+1])]
        for ids in ((0,1,2),(0,2,3)):
            tr=[vertices[t]for t in ids];xyz=[v[:3]for v in tr]
            a,c,d=xyz;cross=[(c[1]-a[1])*(d[2]-a[2])-(c[2]-a[2])*(d[1]-a[1]),(c[2]-a[2])*(d[0]-a[0])-(c[0]-a[0])*(d[2]-a[2]),(c[0]-a[0])*(d[1]-a[1])-(c[1]-a[1])*(d[0]-a[0])]
            if any(cross):triangles[k].append(tr)
# Close only the final blind end, never any of the passages.
last=rings[-1];centre=tuple(round(sum(p[k]for p in last)/32)for k in range(3))
for j in range(32):
    xyz=[last[j],centre,last[(j+1)%32]]
    if len(set(xyz))==3:triangles[16].append([vv(v,j,sections[-1][1])for v in xyz])

# Native static-collision node storage is finite. Share the same floor and
# opening rings, but use every second wall/longitudinal point for collision.
# Rendering subdivision must never multiply the engine's SSNode list past max.
def inner_collision(ring,floor):
    return [(round(x*(1-.12*min(1,max(0,(y-floor)/45)))),round(y-16*min(1,max(0,(y-floor)/45))),z)for x,y,z in ring]
collisionrings=[inner_collision(r,sections[j][1])for j,r in enumerate(rings)if j%2==0]
if (len(rings)-1)%2:collisionrings.append(inner_collision(rings[-1],sections[-1][1]))
indices=list(range(0,29,2))
for aa,cc in zip(collisionrings,collisionrings[1:]):
    for j,k in zip(indices,indices[1:]+indices[:1]):
        q=[aa[j],cc[j],cc[k],aa[k]]
        for ids in ((0,1,2),(0,2,3)):
            xyz=[q[i]for i in ids]
            a,c,d=xyz
            cross=[(c[1]-a[1])*(d[2]-a[2])-(c[2]-a[2])*(d[1]-a[1]),(c[2]-a[2])*(d[0]-a[0])-(c[0]-a[0])*(d[2]-a[2]),(c[0]-a[0])*(d[1]-a[1])-(c[1]-a[1])*(d[0]-a[0])]
            if any(cross):faces.append((0,xyz))
for j,k in zip(indices,indices[1:]+indices[:1]):
    xyz=[collisionrings[-1][j],centre,collisionrings[-1][k]]
    if len(set(xyz))==3:faces.append((0,xyz))

vertexdata=bytearray();groups=[]
for k,tris in enumerate(triangles):
    calls=[(0xda380003,identity),*material(k)]
    for vertices,tt in batches(tris):
        off=append(vertexdata,b''.join(struct.pack('>3hH2h4B',*v)for v in vertices),16)
        calls.append((0x01000000|(len(vertices)<<12)|(len(vertices)<<1),0x0d000000|off))
        for j in range(0,len(tt),2):calls.append((0x06000000|tri_bits(*tt[j]),tri_bits(*tt[j+1]))if j+1<len(tt)else(0x05000000|tri_bits(*tt[j]),0))
    calls.append((0xdf000000,0));groups.append(segment_ptr(3,append(room,b''.join(struct.pack('>2I',*v)for v in calls),8)))
rest=segment_ptr(3,append(room,vertexdata,16));buffers=[segment_ptr(3,append(room,vertexdata,16))for _ in range(3)]
loft=segment_ptr(3,append(room,b''.join(struct.pack('>2I',a,z)for a,z in[*[(0xde000000,g)for g in groups],(0xdf000000,0)]),8))
body=segment_ptr(3,append(room,struct.pack('>8I',0xdb060034,0,0xde000000,loft,0xdb060034,0,0xdf000000,0),8))
root=segment_ptr(3,append(room,struct.pack('>6I',0xde000000,mouth,0xde000000,body,0xdf000000,0),8))
# Water is the original mouth CI8 water and palette, drawn only as POLY_XLU.
# A small transparent depth leaves Link wading while actors retain stable footing.
waterboxes=[]
# Read the supplied mouth's actual 27 water triangles; do not turn them into
# opaque floor geometry, and do not call their original OPA-era material.
vcache={}
for at in range(0x3fe0,0x4058,8):
    a,z=struct.unpack_from('>2I',oldmouth,at);op=a>>24
    if op==1:
        count=(a>>12)&255;dest=((a>>1)&127)-count
        for j in range(count):
            v=struct.unpack_from('>3hH2h4B',oldmouth,(z&0xffffff)+j*16)
            vcache[dest+j]=(*transform(v[:3]),0,*v[4:6],180,198,219,88)
    if op in(5,6):
        for word in([a]if op==5 else[a,z]):watertri.append([vcache[((word>>shift)&255)//2]for shift in(16,8,0)])
for k in range(3):
    zfront,zback,floor=70-660*k,-280-660*k,-320-40*k
    pts=[]
    for q,r in zip(sections,rings):
        if zback<=q[0]<=zfront:
            yy=floor+3;cross=[]
            for a,c in zip(r,r[1:]+r[:1]):
                if (a[1]-yy)*(c[1]-yy)<0:
                    f=(yy-a[1])/(c[1]-a[1]);cross.append(a[0]+(c[0]-a[0])*f)
            if cross:pts.append((q[0],min(cross)+1,max(cross)-1))
    for a,c in zip(pts,pts[1:]):
        for u,v in zip((0,.22,.78),( .22,.78,1)):
            points=[]
            for q,t in ((a,u),(a,v),(c,v),(c,u)):
                x=round(q[1]+(q[2]-q[1])*t);z=round(q[0]);fade=min(1,(zfront-z)/30,(z-zback)/30)
                alpha=round(88*max(0,fade)*(0 if t in (0,1) else 1))
                points.append((x,floor+3,z,0,x*10,z*10,180,198,219,alpha))
            for ids in((0,1,2),(0,2,3)):watertri.append([points[j]for j in ids])
    waterboxes.append((-190,floor+3,zback,380,zfront-zback))
wcalls=[(0xda380003,identity)]
for at in range(0x3f30,0x3fe0,8):
    a,z=struct.unpack_from('>2I',oldmouth,at)
    if a>>24==0xfd:z=textures[z]
    if a>>24==0xfc:a,z=0xfc121824,0xff33ffff # TEXEL0 * SHADE, including vertex alpha.
    if a==0xe200001c:z=0x005049d8
    wcalls.append((a,z))
for vertices,tt in batches(watertri):
    ptr=segment_ptr(3,append(room,b''.join(struct.pack('>3hH2h4B',*v)for v in vertices),16))
    wcalls.append((0x01000000|(len(vertices)<<12)|(len(vertices)<<1),ptr))
    for j in range(0,len(tt),2):wcalls.append((0x06000000|tri_bits(*tt[j]),tri_bits(*tt[j+1]))if j+1<len(tt)else(0x05000000|tri_bits(*tt[j]),0))
wcalls.append((0xdf000000,0))
waters=[segment_ptr(3,append(room,b''.join(struct.pack('>2I',*v)for v in wcalls),8))for _ in range(3)]
water=waters[0]
tile_index=next(j for j,(a,z)in enumerate(wcalls)if a>>24==0xf2)
water_tiles=[q+tile_index*8 for q in waters]

props=json.loads((P/'props-original.json').read_text());props.update(json.loads((P/'props.json').read_text()))
propdl=[0]*7;cache={}
for name,index in(('raab',0),('squid',1),('skeleton',2),('bones',3),('tv',4),('woody',5)):
    prop=copy.deepcopy(props[name])
    if name=='squid':
        prop['faces']=[(n,[(*[round(v[j]*(2 if j==1 else 1.4))for j in range(3)],*v[3:])for v in tr])for n,tr in prop['faces']]
    prop['faces']=[(n,[(*v[:5],*[round(c*.77)for c in v[5:8]])for v in tr])for n,tr in prop['faces']]
    if name=='squid':
        from squid_cutout import model as squid_model
        propdl[index]=squid_model(room,prop,Path(__file__).with_name('assets')/'squid-original.png')
    else:propdl[index]=segment_ptr(3,model(room,prop,cache))
entries=[(0,0,0,0,0),(31,0,0,0,0),(8,43,-320,-134,0),(9,-62,-315,-145,40),
         (12,-110,-320,-75,90),(10,43,-360,-794,0),(13,-80,-360,-800,20),(11,43,-400,-1454,0)]
actors=append(room,b''.join(struct.pack('>H6hH',0x31,x,y,z,7,(yaw<<7)|127,127,role)for role,x,y,z,yaw in entries))
display=append(room,struct.pack('>2I',root,water),8);shape=append(room,struct.pack('>BB2xII',0,1,segment_ptr(3,display),segment_ptr(3,display+8)))
commands=[command(0x16,0,7),command(8),command(0x12,0,0x01010000),command(0x10,0,0xffff0100),command(0xa,0,segment_ptr(3,shape)),command(1,len(entries),segment_ptr(3,actors)),command(0x14)]
room[:8*len(commands)]=b''.join(commands)
# The cabinet is solid, small floor props are not obstacles.
x0,x1,z0,z1,y,Y=-120,-100,-91,-59,-320,-294
for q in[[(x0,y,z0),(x1,y,z0),(x1,Y,z0),(x0,Y,z0)],[(x1,y,z1),(x0,y,z1),(x0,Y,z1),(x1,Y,z1)],[(x0,y,z1),(x0,y,z0),(x0,Y,z0),(x0,Y,z1)],[(x1,y,z0),(x1,y,z1),(x1,Y,z1),(x1,Y,z0)],[(x0,Y,z1),(x1,Y,z1),(x1,Y,z0),(x0,Y,z0)]]:faces.append((0,q))
vr=place(b,1561,room,compress=False)
scene=bytearray(source);col=Collision()
for kind,points in faces:
    col.surface=kind
    if len(points)==3:col.triangles(points,[(0,1,2)])
    else:col.quad(*points)
collision=new_collision(scene,col);cam=struct.unpack_from('>I',scene,collision+32)[0]&0xffffff;struct.pack_into('>h',scene,cam,0x11)
surfaces=append(scene,struct.pack('>6I',0,0,0,0x10,0x100,0));struct.pack_into('>I',scene,collision+28,segment_ptr(2,surfaces))
# Exact original mouth water box, rescaled with its surface polygon.
_,_,hc=get_command(mouthscene,0,3);nw,wp=struct.unpack_from('>H2xI',mouthscene,hc+36)
for j in range(nw):
    x,y,z,sx,sz=struct.unpack_from('>5h',mouthscene,(wp&0xffffff)+j*16)
    a=transform((x,y,z));c=transform((x+sx,y,z+sz));waterboxes.append((*a,c[0]-a[0],c[2]-a[2]))
wb=append(scene,b''.join(struct.pack('>5h2xI',*q,0x3f<<13)for q in waterboxes));struct.pack_into('>H2xI',scene,collision+36,len(waterboxes),segment_ptr(2,wb))
rl=append(scene,struct.pack('>2I',*vr));spawn=append(scene,struct.pack('>H6hH',0,*transform((0,-218,320)),7,(180<<7)|127,127,0x0dff));spawnmap=append(scene,b'\0\0')
_,_,exitp=get_command(mouthscene,0,0x13);exits=append(scene,mouthscene[exitp:exitp+2]);assert scene[exits:exits+2]==b'\x12\0'
_,n,lp=get_command(source,0,0xf);lights=bytearray(source[lp:lp+n*22])
for at in range(0,len(lights),22):
    lights[at:at+3]=bytes((38,27,34));lights[at+6:at+9]=bytes((74,57,66));lights[at+12:at+15]=bytes((35,44,55));lights[at+15:at+18]=bytes((17,12,22))
li=append(scene,lights)
commands=[command(6,0,segment_ptr(2,spawnmap)),command(0,1,segment_ptr(2,spawn)),command(3,0,segment_ptr(2,collision)),command(4,1,segment_ptr(2,rl)),command(0x11,0,0x100),command(0x13,0,segment_ptr(2,exits)),command(0x1b),command(0xf,n,segment_ptr(2,li)),command(0x15,0,86),command(0x14)]
scene[:len(commands)*8]=b''.join(commands);write_scene(b,1,place(b,1560,scene))
# Preserve dialogue ID; explicit semantic pages and accurate floating font widths.
pages=[['Jaa, meine Damen und Herren.','Ich bin hier in so einer Art Wal.'],['Von außen war der deutlich größer.','Innen eher Einzimmerwohnung.'],['Aber gut: zentrale Lage,','fließend Wasser.'],['Und da liegt ein Tintenfisch.','Der ist vermutlich schon länger hier.'],['Hör mal, wenn du den Ausgang','findest, sag Bescheid.'],['Ich habe mit dem Vermieter noch','ein Hühnchen zu rupfen.']]
bank,table=b.r.read(41),b.r.read(46);newbank=bytearray();newtable=bytearray()
font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];widths=[float(v)*.75 for v in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
assert all(sum(widths[c-32]for c in encode(line))<=218 for page in pages for line in page)
for at in range(0,len(table)-8,8):
    tid,style,start,end=struct.unpack_from('>HHI4xI',table,at);raw=bank[start&0xffffff:end&0xffffff]
    if tid==0x2f80:raw=raw[:11]+b'\x10'.join(b'\x11'.join(encode(line)for line in page)for page in pages)+b'\xbf';raw=raw.ljust((len(raw)+3)&~3,b'\0')
    newtable.extend(struct.pack('>HHI',tid,style,0x07000000|len(newbank)));newbank.extend(raw)
newtable.extend(struct.pack('>HHI',0xffff,0,0x07000000|len(newbank)))
oldvr=b.r.entries[46][:2];newvr=place(b,46,newtable,compress=False)
for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
    val=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&0xffff
    assert struct.unpack_from('>I',b.code,off)[0]==opcode|val(oldvr[which]);struct.pack_into('>I',b.code,off,opcode|val(newvr[which]))
# Retain the current native Bullworm sequence pointer, soundfonts and hints.
ent=0x109b20+0x31*32;vs,ve,base,end,_,prof,_,_=struct.unpack_from('>8I',b.code,ent);old=bytes(b.r.read(1583));oi=16+struct.unpack_from('>h',old,18)[0];meta=bytearray(old[oi:oi+280]);assert len(meta)==280
struct.pack_into('>48I',meta,0,rest,len(vertexdata)//16,*buffers,*([0]*43));struct.pack_into('>4I',meta,64,segment_ptr(3,display),*waters);struct.pack_into('>3I',meta,128,*water_tiles);struct.pack_into('>7I',meta,192,*propdl);struct.pack_into('>3I',meta,244,body,0,0);meta[256:280]=bytes(24)
code,sym=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,old[prof-base:prof-base+32],16);info=append(data,meta,16)
for j,name in enumerate(('init','destroy','update','draw')):
    origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;assert -32768<=imm<32768
    struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,0x1a0,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));vractor=place(b,1583,data);struct.pack_into('>8I',b.code,ent,*vractor,base,base+len(data),0,base+profile,0,0)
place(b,41,newbank,grow=False,compress=False);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);out.write_bytes(b.r.data)
report={'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'roomBytes':len(room),'sceneBytes':len(scene),'nativeRooms':1,'loadingBoundaryActors':0,'opaquePassageCaps':0,'ringCount':len(rings),'skinTriangles':sum(map(len,triangles)),'restVertexBytes':len(vertexdata),'RSPVertexBuffers':3,'collisionVertices':len(col.vertices),'collisionTriangles':len(col.polygons),'waterBoxes':waterboxes,'mouthUniformScale':.65,'originalMouthWaterDrawPass':'POLY_XLU','originalTexturePatternsRetained':True,'RaabTextID':'2F80','RaabPages':pages,'musicMetadataUnchanged':meta[232:244]==old[oi+232:oi+244]}
out.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
