import pathlib,struct,json,math,sys
from PIL import Image
R=pathlib.Path(sys.argv[1])if len(sys.argv)>1 else pathlib.Path('/tmp/model-check/extracted');O=pathlib.Path(sys.argv[2])if len(sys.argv)>2 else pathlib.Path('/tmp/model-check/converted');O.mkdir(exist_ok=True,parents=True)
mdl=(R/'models/fn_pyrocynical.mdl').read_bytes();vvd=(R/'models/fn_pyrocynical.vvd').read_bytes();vtx=(R/'models/fn_pyrocynical.dx90.vtx').read_bytes()
def u(r,o):assert 0<=o<=len(r)-4;return struct.unpack_from('<I',r,o)[0]
def st(r,o):return r[o:].split(b'\0')[0].decode(errors='replace')
assert mdl[:4]==b'IDST'and u(mdl,4)==48
assert vvd[:4]==b'IDSV'and u(vvd,4)==4
checksum=u(mdl,8);assert u(vvd,8)==checksum==u(vtx,16)
materials=[st(mdl,u(mdl,208)+i*64+u(mdl,u(mdl,208)+i*64))for i in range(u(mdl,204))]
for p in R.rglob('*.vtf'):
 r=p.read_bytes();w,h=struct.unpack_from('<2H',r,16);fmt=u(r,52);head=u(r,12);mips=r[56];lw,lh=r[61:63];off=head+max(1,(lw+3)//4)*max(1,(lh+3)//4)*8
 if fmt==15:
  for level in reversed(range(mips)):
   x,y=max(1,w>>level),max(1,h>>level);sz=max(1,(x+3)//4)*max(1,(y+3)//4)*16
   if level==0:Image.frombytes('RGBA',(x,y),r[off:off+sz],'bcn',3).save(O/(p.stem+'.png'))
   off+=sz
vertices=[]
for j in range(u(vvd,16)):
 off=u(vvd,56)+j*48;v=struct.unpack_from('<3f4B3f3f2f',vvd,off);vertices.append(v)
tris=[];counts=[];groups=[]
for bi in range(u(mdl,232)):
 bp=u(mdl,236)+bi*16;nm=u(mdl,bp+4);chosen=0
 # Default costume, no optional TV, no duplicate clothing variants.
 model=bp+u(mdl,bp+12)+148*chosen;base=u(mdl,model+84)//48
 vb=u(vtx,32)+bi*8;vm=vb+u(vtx,vb+4)+chosen*8;lod=vm+u(vtx,vm+4)
 count0=len(tris)
 for mi in range(u(mdl,model+72)):
  mesh=model+u(mdl,model+76)+mi*116;mat=u(mdl,mesh);start=base+u(mdl,mesh+12)
  xm=lod+u(vtx,lod+4)+mi*9
  for gi in range(u(vtx,xm)):
   g=xm+u(vtx,xm+4)+gi*25;nv=u(vtx,g);ni=u(vtx,g+8);vo=g+u(vtx,g+4);io=g+u(vtx,g+12);indices=struct.unpack_from('<'+str(ni)+'H',vtx,io)
   remap=[struct.unpack_from('<H',vtx,vo+j*9+4)[0]+start for j in range(nv)]
   for si in range(u(vtx,g+16)):
    strip=g+u(vtx,g+20)+si*27;n=u(vtx,strip);at=u(vtx,strip+4);flags=vtx[strip+18];seq=indices[at:at+n]
    faces=[seq[j:j+3]for j in range(0,n,3)]if flags&1 else[(seq[j],seq[j+1],seq[j+2])if j%2==0 else(seq[j+1],seq[j],seq[j+2])for j in range(n-2)]
    for t in faces:
     ids=[remap[k]for k in t];assert all(k<len(vertices)for k in ids)
     # DX90 VTX triangles are clockwise relative to the Source normals.
     # Blender/F3DEX2 require the opposite order for outward-facing surfaces.
     if len(set(ids))==3:tris.append((materials[mat],[ids[0],ids[2],ids[1]]))
 label=st(mdl,bp+u(mdl,bp));counts.append({'bodypart':label,'triangles':len(tris)-count0});groups.append({'name':label,'faces':tris[count0:]})
with(O/'character.obj').open('w')as f:
 f.write('mtllib character.mtl\n')
 for v in vertices:f.write('v %f %f %f\n'%tuple(v[7:10]))
 for v in vertices:f.write('vt %f %f\n'%(v[13],1-v[14]))
 for v in vertices:f.write('vn %f %f %f\n'%tuple(v[10:13]))
 last=None
 for mat,t in tris:
  if mat!=last:f.write('usemtl '+mat+'\n');last=mat
  f.write('f '+' '.join(f'{j+1}/{j+1}/{j+1}'for j in t)+'\n')
with(O/'character.mtl').open('w')as f:
 for mat in materials:
  f.write(f'newmtl {mat}\nKd 1 1 1\nmap_Kd '+('body.png'if mat.lower()=='body'else'eyeball_l.png')+'\n')
report={'model':'FN_Pyrocynical','sourceVersion':48,'vertices':len(vertices),'defaultTriangles':len(tris),'bones':u(mdl,156),'animations':u(mdl,180),'bodyparts':counts,'optionalTVHead':True,'optionalJacket':True}
(O/'source_mesh.json').write_text(json.dumps({'triangleWinding':'CCW','uvOrigin':'bottom-left','vertices':[{'position':v[7:10],'normal':v[10:13],'uv':[v[13],1-v[14]],'weights':[[v[3+j],v[j]]for j in range(v[6])]}for v in vertices],'groups':groups},separators=(',',':')))
(O/'model.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
