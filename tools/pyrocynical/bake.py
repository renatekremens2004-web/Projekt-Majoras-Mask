"""Import exact Source vertex weights and preserve face detail before N64 baking."""
import bpy,sys,struct,json,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from PIL import Image
args=sys.argv[sys.argv.index('--')+1:]
P,OUT=map(Path,args);OUT.mkdir(parents=True,exist_ok=True)
r=(P/'extracted/models/fn_pyrocynical.mdl').read_bytes();source=json.loads((P/'converted/source_mesh.json').read_text())
assert source.get('triangleWinding')=='CCW'and source.get('uvOrigin')=='bottom-left','Re-export with the corrected Source reader'
u=lambda at:struct.unpack_from('<I',r,at)[0]
name=lambda at:r[at:].split(b'\0')[0].decode()
bpy.ops.wm.read_factory_settings(use_empty=True)
names=[];parents=[];world=[]
for j in range(u(156)):
 at=u(160)+j*216;n=name(at+u(at));parent=struct.unpack_from('<i',r,at+4)[0]
 pos=Vector(struct.unpack_from('<3f',r,at+32));q=struct.unpack_from('<4f',r,at+44)
 local=Matrix.Translation(pos)@Quaternion((q[3],*q[:3])).to_matrix().to_4x4()
 names.append(n);parents.append(parent);world.append(world[parent]@local if parent>=0 else local)
budgets={'model':650,'Jacket':260,'body':100,'arm':190,'plants':160,'feets':210}
objects=[];counts=[]
for group in source['groups']:
 for material in sorted({mat for mat,ids in group['faces']}):
  triangles=[ids for mat,ids in group['faces']if mat==material]
  ids=sorted({j for tri in triangles for j in tri});index={j:i for i,j in enumerate(ids)};verts=[source['vertices'][j]for j in ids]
  mesh=bpy.data.meshes.new(group['name']+'_'+material)
  mesh.from_pydata([v['position']for v in verts],[],[[index[j]for j in tri]for tri in triangles]);mesh.update()
  mesh.normals_split_custom_set_from_vertices([v['normal']for v in verts]);uv=mesh.uv_layers.new(name='Source UV')
  eye=material.startswith('eyeball')
  if eye:
   image=Image.open(P/'converted/pupil_l.png').convert('RGBA')
   xmin,xmax=min(v['position'][0]for v in verts),max(v['position'][0]for v in verts)
   zmin,zmax=min(v['position'][2]for v in verts),max(v['position'][2]for v in verts)
   coords=[((v['position'][0]-xmin)/(xmax-xmin),(v['position'][2]-zmin)/(zmax-zmin))for v in verts]
  else:
   image=Image.open(P/'converted/body.png').convert('RGBA');w,h=image.size
   # Crop each part before reducing its atlas; retain useful texels at native size.
   x0=max(0,math.floor(min(v['uv'][0]for v in verts)*w)-2);x1=min(w,math.ceil(max(v['uv'][0]for v in verts)*w)+2)
   y0=max(0,math.floor((1-max(v['uv'][1]for v in verts))*h)-2);y1=min(h,math.ceil((1-min(v['uv'][1]for v in verts))*h)+2)
   image=image.crop((x0,y0,x1,y1))
   coords=[((v['uv'][0]*w-x0)/(x1-x0),(v['uv'][1]*h-(h-y1))/(y1-y0))for v in verts]
  for loop in mesh.loops:uv.data[loop.index].uv=coords[loop.vertex_index]
  for poly in mesh.polygons:poly.use_smooth=True
  imagefile=OUT/(mesh.name+'.png');image.save(imagefile)
  mat=bpy.data.materials.new(mesh.name);mat.use_nodes=True;tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(imagefile));tex.extension='EXTEND'
  bsdf=mat.node_tree.nodes.get('Principled BSDF');mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color']);bsdf.inputs['Roughness'].default_value=.85;mesh.materials.append(mat)
  obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(obj)
  for n in names:obj.vertex_groups.new(name=n)
  for i,v in enumerate(verts):
   assert abs(sum(weight for bone,weight in v['weights'])-1)<.001
   for bone,weight in v['weights']:
    if weight>0:obj.vertex_groups[bone].add([i],weight,'REPLACE')
  bpy.context.view_layer.objects.active=obj;obj.select_set(True);target=64 if eye else budgets[group['name']]
  # Source splits vertices at normal/UV seams. Weld their positions before
  # collapse; UVs remain per corner so the texture seams are preserved.
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0001);bpy.ops.object.mode_set(mode='OBJECT')
  mod=obj.modifiers.new('Part-specific N64 reduction','DECIMATE');mod.ratio=min(1,target/len(triangles));mod.use_collapse_triangulate=True
  bpy.ops.object.modifier_apply(modifier=mod.name);obj.select_set(False)
  counts.append({'part':obj.name,'sourceTriangles':len(triangles),'nativeTriangles':len(obj.data.polygons)});objects.append(obj)
for obj in objects:obj.select_set(True)
bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();o=bpy.context.object;o.name='Pyrocynical_N64'
bpy.ops.object.armature_add();arm=bpy.context.object;arm.name='Pyrocynical_Source_Rig'
bpy.ops.object.mode_set(mode='EDIT');arm.data.edit_bones.remove(arm.data.edit_bones[0]);eb=[]
for j,n in enumerate(names):
 bone=arm.data.edit_bones.new(n);bone.matrix=world[j];bone.length=2
 if parents[j]>=0:bone.parent=eb[parents[j]]
 eb.append(bone)
bpy.ops.object.mode_set(mode='OBJECT');mod=o.modifiers.new('Exact Source vertex weights','ARMATURE');mod.object=arm
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'brundle-labor'));import bake_native
bake_native.TEXTURE_SIZE=64;frames=[];rig_poses=[]
for f in range(12):
 walking=f>=4;t=(f-4)*math.tau/8 if walking else f*math.tau/4
 for bone in arm.pose.bones:bone.rotation_mode='QUATERNION';bone.rotation_quaternion=Quaternion()
 for n in ('L_UpperArm','R_UpperArm'):
  axis=arm.data.bones[n].matrix_local.to_3x3().inverted()@Vector((0,1,0));arm.pose.bones[n].rotation_quaternion=Quaternion(axis,math.radians(52)*(1 if n.startswith('L')else-1))
 arm.pose.bones[names[2]].rotation_quaternion=Quaternion((0,1,0),math.radians(1.2)*math.sin(t))
 arm.pose.bones[names[5]].rotation_quaternion=Quaternion((1,0,0),math.radians(4 if walking else 12)*math.sin(t))
 if walking:
  for side,sign in(('L',1),('R',-1)):
   wave=math.sin(t)*sign;hip=math.radians(20)*wave;knee=math.radians(26)*max(0,-wave)
   for n,angle in((side+'_Thigh',hip),(side+'_Calf',knee),(side+'_Paw',-hip-knee)):
    axis=arm.data.bones[n].matrix_local.to_3x3().inverted()@Vector((1,0,0));arm.pose.bones[n].rotation_quaternion=Quaternion(axis,angle)
   n=side+'_UpperArm';axis=arm.data.bones[n].matrix_local.to_3x3().inverted()@Vector((1,0,0));arm.pose.bones[n].rotation_quaternion=Quaternion(axis,-math.radians(12)*wave)@arm.pose.bones[n].rotation_quaternion
 rig_poses.append({bone.name:bone.rotation_quaternion.copy()for bone in arm.pose.bones})
 bpy.context.view_layer.update();graph=bpy.context.evaluated_depsgraph_get();g=bake_native.bake([o],graph,units=1,quantize=False)
 ev=o.evaluated_get(graph);me=ev.to_mesh();me.calc_loop_triangles();normmat=ev.matrix_world.to_3x3().inverted().transposed()
 for (_,corners),tri in zip(g['faces'],me.loop_triangles):
  for vertex,loop in zip(corners,tri.loops):
   normal=(normmat@me.corner_normals[loop].vector).normalized();vertex.extend([round(normal[0]*127)&255,round(normal[2]*127)&255,round(-normal[1]*127)&255])
 ev.to_mesh_clear();frames.append(g)
height=max(v[1]for _,t in frames[0]['faces']for v in t)-min(v[1]for _,t in frames[0]['faces']for v in t);scale=58*16/height
for g in frames:
 floor=min(v[1]for _,tri in g['faces']for v in tri)
 for _,tri in g['faces']:
  for v in tri:v[:3]=[round((q-(floor if j==1 else 0))*scale)for j,q in enumerate(v[:3])]
(OUT/'frames.json').write_text(json.dumps(frames,separators=(',',':')))
arm.animation_data_create();actions=[]
for label,start,count,stride in (('Stand und Kopfbewegung',0,4,8),('Laufen und Armschwung',4,8,4)):
 action=bpy.data.actions.new(label);action.use_fake_user=True;arm.animation_data.action=action;actions.append(action)
 for key in range(count+1):
  for bone in arm.pose.bones:
   bone.rotation_quaternion=rig_poses[start+(key%count)][bone.name];bone.keyframe_insert('rotation_quaternion',frame=1+key*stride,group=bone.name)
 for curve in action.fcurves:
  for key in curve.keyframe_points:key.interpolation='LINEAR'
  curve.modifiers.new('CYCLES')
arm.animation_data.action=actions[0];bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=32;bpy.context.scene.frame_set(1)
for im in bpy.data.images:
 if im.source=='FILE':im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Pyrocynical-N64.blend'))
report={'parts':counts,'nativeTriangles':len(frames[0]['faces']),'sourceWeightsByVertexID':True,'sourceUVVerticalFlip':True,'nativePhases':12}
(OUT/'Importpruefung.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
