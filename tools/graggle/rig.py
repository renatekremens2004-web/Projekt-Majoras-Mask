"""Reduce the supplied Graggle OBJ and add a compact original six-bone rig."""
import bpy,sys,json,math,bmesh
from pathlib import Path
from mathutils import Vector,Matrix
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=str(src/'Graggle.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
o=next(o for o in bpy.context.scene.objects if o.type=='MESH');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
low=min(v.co.z for v in o.data.vertices);height=max(v.co.z for v in o.data.vertices)-low
for v in o.data.vertices:v.co=(v.co-Vector((0,0,low)))*(64/height)
o.data.calc_loop_triangles();source=len(o.data.loop_triangles);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0001);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
# Keep the tiny original pupil surfaces intact; a global decimator can bury them
# inside the simplified white eyeballs. Slight forward clearance prevents z-fighting.
pupil_faces=[p for p in o.data.polygons if o.data.materials[p.material_index].name=='Black' and all(53<v.co.z<57 and v.co.y<-7.5 for v in [o.data.vertices[j] for j in p.vertices])]
pupil_ids=sorted({j for p in pupil_faces for j in p.vertices});remap={j:k for k,j in enumerate(pupil_ids)}
pm=bpy.data.meshes.new('Original pupils');pm.from_pydata([o.data.vertices[j].co+Vector((0,-.4,0)) for j in pupil_ids],[],[[remap[j] for j in p.vertices]for p in pupil_faces]);pm.materials.append(bpy.data.materials['Black']);pupils=bpy.data.objects.new('Original pupils',pm);bpy.context.collection.objects.link(pupils)
bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[p.index]for p in pupil_faces],context='FACES');bm.to_mesh(o.data);bm.free()
# Protect fine face details instead of collapsing the whole figure uniformly.
protect=o.vertex_groups.new(name='Facial detail')
for v in o.data.vertices:protect.add([v.index],1.0 if v.co.z>43 else .1,'REPLACE')
mod=o.modifiers.new('N64 silhouette reduction','DECIMATE');mod.ratio=.14;mod.vertex_group=protect.name;mod.vertex_group_factor=.4;mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name);o.vertex_groups.clear();pupils.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
names=['body','head','arm_L','arm_R','leg_L','leg_R'];parents=[-1,0,0,0,0,0];pivots=[(0,0,25),(0,0,43),(11,0,37),(-11,0,37),(5,0,18),(-5,0,18)]
for n in names:o.vertex_groups.new(name=n)
for v in o.data.vertices:
 x,y,z=v.co;j=1 if z>42 else (4 if x>0 else 5)if z<19 else(2 if x>0 else 3)if abs(x)>11 else 0;o.vertex_groups[names[j]].add([v.index],1,'REPLACE')
arm=bpy.data.armatures.new('GraggleSkeleton');rig=bpy.data.objects.new('GraggleRig',arm);bpy.context.collection.objects.link(rig);o.select_set(False);rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
for j,n in enumerate(names):
 b=arm.edit_bones.new(n);b.head=pivots[j];b.tail=Vector(pivots[j])+Vector((0,0,2))
 if parents[j]>=0:b.parent=arm.edit_bones[names[parents[j]]]
bpy.ops.object.mode_set(mode='OBJECT');mod=o.modifiers.new('GraggleSkeleton','ARMATURE');mod.object=rig;o.parent=rig
parts=[];o.data.calc_loop_triangles();trisBy={}
for tri in o.data.loop_triangles:
 mat=o.data.materials[tri.material_index];key=mat.name
 if key not in trisBy:
  color=mat.diffuse_color;im=bpy.data.images.new(key,32,32,alpha=True);im.pixels=[*color[:3],1]*1024;im.filepath_raw=str(out/(key+'.png'));im.file_format='PNG';im.save();trisBy[key]=[]
 corners=[]
 for li in tri.loops:
  v=o.data.vertices[o.data.loops[li].vertex_index];p=v.co;n=o.data.corner_normals[li].vector;weights=[0]*6
  for g in v.groups:weights[g.group]=g.weight
  corners.append([.5,.5,p.x*16,p.z*16,-p.y*16,n.x,n.z,-n.y,*weights])
 trisBy[key].append(corners)
for key,tris in trisBy.items():parts.append({'texture':key+'.png','triangles':tris})
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));rig.animation_data_create();animations={}
for mode in('Idle','Walk','Talk'):
 action=bpy.data.actions.new(mode);action.use_fake_user=True;rig.animation_data.action=action;poses=[]
 for frame in range(32):
  t=frame*math.tau/32
  for j,n in enumerate(names):
   p=rig.pose.bones[n];p.rotation_mode='XYZ';p.rotation_euler=(0,0,0);p.location=(0,0,0)
   if j==0:p.rotation_euler.y=.015*math.sin(t)
   if j==1:p.rotation_euler=(.035*math.sin(t*2),.055*math.sin(t),0)
   if j in(2,3):p.rotation_euler.z=(-1 if j==2 else 1)*(1.15+(.16 if mode=='Talk'else .025)*math.sin(t))
   if mode=='Talk'and j==1:p.rotation_euler.x+=.06*math.sin(t*2)
   if mode=='Walk'and j in(4,5):p.rotation_euler.x=(1 if j==4 else-1)*.25*math.sin(t)
   p.keyframe_insert('rotation_euler',frame=frame+1);p.keyframe_insert('location',frame=frame+1)
  bpy.context.scene.frame_set(frame+1);bpy.context.view_layer.update();mat=[]
  for n in names:
   pb=rig.pose.bones[n];m=C@(pb.matrix@pb.bone.matrix_local.inverted())@C.inverted();m.translation*=16;mat.append([list(row)for row in m])
  poses.append(mat)
 animations[mode]=poses
rig.animation_data.action=bpy.data.actions['Idle'];s=bpy.context.scene;s.frame_start=1;s.frame_end=32;s.frame_set(1)
(out/'rigged.json').write_text(json.dumps({'parts':parts,'bones':names,'animations':animations,'heightWorld':64,'sourceTriangles':source,'triangles':len(o.data.loop_triangles)}))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Graggle-N64.blend'))
# Material-colour inspection; this preview is explicitly separate from gameplay.
for mat in o.data.materials:
 if mat.use_nodes:
  bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(0,0,0,1);bs.inputs['Roughness'].default_value=.9
bpy.ops.object.camera_add(location=(100,-180,70));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,33))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=83;s.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-30,-70,100));bpy.context.object.data.energy=150000;bpy.context.object.data.size=80;s.world=bpy.data.worlds.new('World');s.world.color=(.2,.2,.2);s.render.engine='BLENDER_EEVEE_NEXT';s.eevee.taa_render_samples=16;s.render.resolution_x=720;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.filepath=str(out/'Modellkontrolle.png');bpy.ops.render.render(write_still=True)
print('RESULT',source,len(o.data.loop_triangles))
