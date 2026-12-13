"""Rig the supplied Tinkercad OBJ without replacing its source silhouette."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=str(src/'tinker.obj'),forward_axis='Y',up_axis='Z')
obs=[o for o in bpy.data.objects if o.type=='MESH'];names=['body','head','arm_L','arm_R','leg_L','leg_R','stem','flower'];parents=[-1,0,0,0,0,0,1,6];factor=30/140;C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
# All imported coordinates are normalized to an upright, thirty-unit character.
for ob in obs:
 world=ob.matrix_world.copy()
 for v in ob.data.vertices:v.co=(world@v.co-Vector((6,0,-1)))*factor
 ob.matrix_world.identity();bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 dec=ob.modifiers.new('N64 reduction','DECIMATE');dec.ratio=.58;bpy.ops.object.modifier_apply(modifier=dec.name);ob.select_set(False)
 for n in names:ob.vertex_groups.new(name=n)
 for v in ob.data.vertices:
  x,y,z=v.co
  j=7 if z>23 else 6 if z>20 else 1 if z>10 else (4 if x>0 else 5)if z<4.6 else (2 if x>0 else 3)if abs(x)>4 else 0
  ob.vertex_groups[names[j]].add([v.index],1,'REPLACE')
arm=bpy.data.armatures.new('PastelSkeleton');rig=bpy.data.objects.new('PastelPikminRig',arm);bpy.context.collection.objects.link(rig);rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
pivots=[(0,0,6),(0,0,11),(4,0,8),(-4,0,8),(2,0,4.6),(-2,0,4.6),(0,0,20),(0,0,23)]
for j,n in enumerate(names):
 b=arm.edit_bones.new(n);b.head=pivots[j];b.tail=Vector(pivots[j])+Vector((0,0,2))
 if parents[j]>=0:b.parent=arm.edit_bones[names[parents[j]]]
bpy.ops.object.mode_set(mode='OBJECT');parts=[]
for ob in obs:
 mod=ob.modifiers.new('PastelSkeleton','ARMATURE');mod.object=rig;ob.parent=rig;ob.data.calc_loop_triangles();trisBy={}
 for tri in ob.data.loop_triangles:
  mat=ob.data.materials[tri.material_index];col=mat.diffuse_color;key=mat.name
  if key not in trisBy:
   im=bpy.data.images.new(key,32,32,alpha=True);im.pixels=list(col)*1024;im.filepath_raw=str(out/(key+'.png'));im.file_format='PNG';im.save();trisBy[key]=[]
  corners=[]
  for li in tri.loops:
   v=ob.data.vertices[ob.data.loops[li].vertex_index];p=v.co;n=ob.data.loops[li].normal;w=[0]*8
   for g in v.groups:w[g.group]=g.weight
   corners.append([.5,.5,p.x*16,p.z*16,-p.y*16,n.x,n.z,-n.y,*w])
  trisBy[key].append(corners)
 for key,tris in trisBy.items():parts.append({'texture':key+'.png','triangles':tris})
rig.animation_data_create();animations={}
for mode in('Idle','Walk','Talk'):
 action=bpy.data.actions.new(mode);action.use_fake_user=True;rig.animation_data.action=action;poses=[]
 for frame in range(32):
  t=frame*math.tau/32
  for j,n in enumerate(names):
   p=rig.pose.bones[n];p.rotation_mode='XYZ';p.rotation_euler=(0,0,0);p.location=(0,0,0)
   if j==0:p.location.z=.10*math.sin(t)
   if j==1:p.rotation_euler.y=.04*math.sin(t)
   if j==6:p.rotation_euler.y=.09*math.sin(t)
   if j==7:p.rotation_euler.x=.1*math.sin(t)
   if mode=='Walk'and j in(4,5):p.rotation_euler.x=(1 if j==4 else -1)*.4*math.sin(t)
   if mode=='Talk'and j in(2,3):p.rotation_euler.y=(1 if j==2 else-1)*(.18+.1*math.sin(t))
   p.keyframe_insert('rotation_euler',frame=frame+1);p.keyframe_insert('location',frame=frame+1)
  bpy.context.scene.frame_set(frame+1);bpy.context.view_layer.update();mat=[]
  for n in names:
   pb=rig.pose.bones[n];m=C@(pb.matrix@pb.bone.matrix_local.inverted())@C.inverted();m.translation*=16;mat.append([list(row)for row in m])
  poses.append(mat)
 animations[mode]=poses
 track=rig.animation_data.nla_tracks.new();track.strips.new(mode,1,action);track.mute=True
rig.animation_data.action=bpy.data.actions['Idle'];s=bpy.context.scene;s.frame_start=1;s.frame_end=32;s.frame_set(1)
(out/'rigged.json').write_text(json.dumps({'parts':parts,'bones':names,'animations':animations,'heightWorld':30}))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pastel-Pikmin.blend'));bpy.ops.export_scene.gltf(filepath=str(out/'Pastel-Pikmin.glb'),export_format='GLB',export_animations=True)
bpy.ops.object.camera_add(location=(43,-85,42));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,15))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=38;s.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-30,-50,60));bpy.context.object.data.energy=60000;bpy.context.object.data.size=60
s.world=bpy.data.worlds.new('World');s.world.color=(.2,.2,.2);s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=720;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.filepath=str(out/'Vorschau.png');bpy.ops.render.render(write_still=True)
print('triangles',sum(len(p['triangles'])for p in parts))
