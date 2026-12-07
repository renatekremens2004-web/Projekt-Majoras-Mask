import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector
root=Path('/tmp/bond-study');out=root/'variants'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
vs=[];vt=[];vn=[];faces=[];mat=None
for l in next((root/'model').glob('*.obj')).read_text().splitlines():
 p=l.split()
 if not p:continue
 if p[0]=='v':vs.append(tuple(map(float,p[1:4])))
 if p[0]=='vt':vt.append(tuple(map(float,p[1:3])))
 if p[0]=='vn':vn.append(tuple(map(float,p[1:4])))
 if p[0]=='usemtl':mat=p[1]
 if p[0]=='f':
  a=[tuple(int(t)-1 for t in s.split('/')) for s in p[1:]]
  for i in range(1,len(a)-1):faces.append((mat,[a[0],a[i],a[i+1]]))
textures={};m=None
for l in next((root/'model').glob('*.mtl')).read_text().splitlines():
 if l.startswith('newmtl '):m=l.split()[1]
 if l.startswith('map_Kd '):textures[m]=l.split()[1]
def material(name,path):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0
 tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path),check_existing=True);tex.interpolation='Closest';tex.extension='EXTEND';m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);return m
common={m:material(m,root/'model'/f) for m,f in textures.items()}
objects=[]
for name,height,xoffset in [('Joko',1.90,-.46),('Klaas',1.73,.46)]:
 mats=list(common.values());names=list(common);headmats={}
 for typ in ['face','hair','skin']:
  headmats[typ]=len(mats);mats.append(material(name+'-'+typ,out/(name+'-'+typ+'.png')))
 points=[(x,-z,y+.004316)for x,y,z in vs]
 mesh=bpy.data.meshes.new(name+'-BondMesh');mesh.from_pydata(points,[],[[e[0]for e in f]for m,f in faces]);mesh.update();obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
 for m in mats:mesh.materials.append(m)
 uv=mesh.uv_layers.new(name='UVMap')
 for poly,(m,face) in zip(mesh.polygons,faces):
  head=int(m.split('-')[-1])>=15
  xyz=[vs[e[0]]for e in face];avg=[sum(p[j]for p in xyz)/3 for j in range(3)]
  # The rear head uses hair and skin, avoiding a repeated face on the back.
  back=head and avg[2]<-.145
  typ='hair'if avg[1]>1.747 else 'skin'
  poly.material_index=headmats[typ if back else 'face']if head else names.index(m)
  for li,entry in zip(poly.loop_indices,face):
   x,y,z=vs[entry[0]]
   uv.data[li].uv=((x+.125)/.16,(y-1.61)/.235)if head else vt[entry[1]]
  poly.use_smooth=False
 scale=height/1.848764;obj.scale=(scale,scale,scale);obj.location=(xoffset+.04,0,0);objects.append(obj)
 # Preserve the unmodified body coordinates and original UVs in the source meshes.
 obj['target_height_m']=height;obj['triangles']=len(faces);obj['source']='GoldenEye tuxedo body; adapted photo-based head diffuse textures'
# Floor and lighting for a real 3D preview.
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.008));floor=bpy.context.object;floor.name='Preview floor';floorMat=bpy.data.materials.new('Floor');floorMat.diffuse_color=(.055,.065,.08,1);floor.data.materials.append(floorMat)
world=bpy.data.worlds.new('Studio');bpy.context.scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.19,.24,1);world.node_tree.nodes['Background'].inputs[1].default_value=.5
for loc,energy,size in [((-3,-4,5),550,4),((3,-2,3),220,3),((0,3,4),400,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);lamp=bpy.context.object;lamp.data.energy=energy;lamp.data.shape='DISK';lamp.data.size=size;lamp.rotation_euler=(Vector((0,0,1.1))-lamp.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='Preview camera';cam.data.type='ORTHO';bpy.context.scene.camera=cam
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=4;scene.render.resolution_x=1400;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
for obj in objects:
 for slot in obj.material_slots:
  if slot.material and slot.material.use_nodes:
   for node in slot.material.node_tree.nodes:
    if node.type=='TEX_IMAGE':node.image.pack()
def shot(label,pos,at,scale):
 cam.location=pos;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
shot('Front',(0,-6,1.25),(0,0,1.0),2.75)
shot('Dreiviertel',(3,-6,2.1),(0,0,1.0),2.75)
# Save with full-body comparison selected, all textures packed for Blender.
cam.location=(0,-6,1.25);cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=2.75
bpy.ops.object.select_all(action='DESELECT')
for obj in objects:obj.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Joko-und-Klaas-Bond.blend'))
# Export the two characters in their comparative positions, without the preview studio.
bpy.ops.wm.obj_export(filepath=str(out/'Joko-und-Klaas-Bond.obj'),export_selected_objects=True,export_materials=True,path_mode='COPY')
