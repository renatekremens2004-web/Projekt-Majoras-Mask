"""Blender: rig supplied geometry, preserving its original meshes and textures."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
source,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(source/'source/model.gltf'))
colors=['Red','Blue','Yellow'];centers=[-.375,0,.375];groups=[[],[],[]]
for obj in list(bpy.data.objects):
 if obj.type!='MESH':continue
 vs=[obj.matrix_world@v.co for v in obj.data.vertices];cx=sum(v.x for v in vs)/len(vs);idx=min(range(3),key=lambda j:abs(cx-centers[j]));groups[idx].append(obj)
# Body, head, two shoulders, two hips, stem and leaf.
names=['body','head','arm_L','arm_R','leg_L','leg_R','stem','leaf']
pivots=[(0,0,.16),(0,0,.28),(.065,0,.26),(-.065,0,.26),(.03,0,.125),(-.03,0,.125),(0,0,.43),(.05,0,.75)]
parents=[-1,0,0,0,0,0,1,6];scale=8/.883*16;export=[]
for idx,objects in enumerate(groups):
 center=centers[idx];parts=[]
 # Flatten export transforms and fix incorrect cross-colour parent links.
 for obj in objects:
  world=obj.matrix_world.copy();nm=world.to_3x3().inverted().transposed();obj.parent=None;obj.matrix_world=world
  for v in obj.data.vertices:v.co=world@v.co-Vector((center,0,0))
  obj.matrix_world.identity();obj.location.x=idx*.4
  # Model forward is Blender -Y, converted to native +Z.
  part=obj.name.split('.')[0];mean=sum((v.co.z for v in obj.data.vertices))/len(obj.data.vertices)
  if part in ('Rightarm','Righthand'):bone=3
  elif part in ('Leftarm','Lefthand'):bone=2
  elif part in ('Rightleg','Rightfoot'):bone=5
  elif part in ('Nose','Leftfoot'):bone=4 # supplied Nose is the left shin
  elif part=='Leaf':bone=7
  elif part=='Body':bone=0
  else:bone=1 # Face, red nose mislabeled Leftleg, yellow ears mislabeled plane
  if obj.data.materials:
   mat=obj.data.materials[0]
   tex=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
   texpath=out/(tex.name.split('.')[0]+'-'+str(idx)+'.png');tex.filepath_raw=str(texpath);tex.file_format='PNG';tex.save()
  else:raise ValueError('Missing source material')
  for n in names:obj.vertex_groups.new(name=n)
  for v in obj.data.vertices:
   j=6 if part=='Head' and v.co.z>.46 else bone;obj.vertex_groups[names[j]].add([v.index],1,'REPLACE')
  obj.data.calc_loop_triangles();tris=[];uv=obj.data.uv_layers.active
  for tri in obj.data.loop_triangles:
   corners=[]
   for li in tri.loops:
    vi=obj.data.loops[li].vertex_index;v=obj.data.vertices[vi];normal=nm@obj.data.loops[li].normal
    w=[0]*8
    for g in v.groups:w[g.group]=g.weight
    p=v.co;st=uv.data[li].uv;corners.append([st.x,1-st.y,p.x*scale,p.z*scale,-p.y*scale,normal.x,normal.z,-normal.y,*w])
   tris.append(corners)
   if part in('Leaf','plane','Leftfoot','Rightfoot'):tris.append(list(reversed(corners)))
  parts.append({'texture':texpath.name,'triangles':tris})
 arm=bpy.data.armatures.new(colors[idx]+'Skeleton');rig=bpy.data.objects.new(colors[idx]+'PikminRig',arm);bpy.context.collection.objects.link(rig);rig.location.x=idx*.4;bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for j,name in enumerate(names):
  b=arm.edit_bones.new(name);b.head=pivots[j];b.tail=Vector(pivots[j])+Vector((0,0,.04));
  if parents[j]>=0:b.parent=arm.edit_bones[names[parents[j]]]
 bpy.ops.object.mode_set(mode='OBJECT')
 for obj in objects:
  mod=obj.modifiers.new('PikminSkeleton','ARMATURE');mod.object=rig;obj.parent=rig;obj.location=(0,0,0)
 rig.animation_data_create();action=bpy.data.actions.new(colors[idx]+'Walk');rig.animation_data.action=action;action.use_fake_user=True
 poses=[]
 for mode in range(2):
  if mode:
   action=bpy.data.actions.new(colors[idx]+'CarryWalk');action.use_fake_user=True;rig.animation_data.action=action
  for frame in range(32):
   wave=math.sin(frame*math.tau/32)
   for j,name in enumerate(names):
    pb=rig.pose.bones[name];pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0);pb.location=(0,0,0)
    if j in(4,5):pb.rotation_euler.x=(1 if j==4 else -1)*.52*wave
    if j in(2,3):pb.rotation_euler.x=(-1.35+.06*wave)if mode else(-1 if j==2 else 1)*.38*wave
    if j==1:pb.rotation_euler.y=.045*wave
    if j==6:pb.rotation_euler.y=.09*wave
    if j==7:pb.rotation_euler.x=.16*wave
    if j==0:pb.location.z=.006*abs(wave)
    pb.keyframe_insert('rotation_euler',frame=frame+1);pb.keyframe_insert('location',frame=frame+1)
   bpy.context.scene.frame_set(frame+1);bpy.context.view_layer.update();mat=[]
   for name in names:
    pb=rig.pose.bones[name];m=pb.matrix@pb.bone.matrix_local.inverted();# Blender XYZ -> native X,Z,-Y
    from mathutils import Matrix
    c=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));m=c@m@c.inverted();m.translation*=scale
    mat.append([[float(x)for x in row]for row in m])
   poses.append(mat)
 track=rig.animation_data.nla_tracks.new();track.name=colors[idx]+'CarryWalk';track.strips.new(colors[idx]+'CarryWalk',1,action);track.mute=True
 rig.animation_data.action=bpy.data.actions[colors[idx]+'Walk']
 export.append({'color':colors[idx],'parts':parts,'poses':poses,'bones':names,'parents':parents,'heightWorld':8})
 bpy.ops.object.select_all(action='DESELECT')
(out/'rigged.json').write_text(json.dumps(export));bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=32;bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pikmin-Rigged.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'Pikmin-Rigged.glb'),export_format='GLB',export_animations=True)
# A labelled asset preview; gameplay screenshots are captured separately.
bpy.ops.object.camera_add(location=(1.6,-2.8,1.35));cam=bpy.context.object;cam.rotation_euler=(Vector((.4,0,.42))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.6
bpy.ops.object.light_add(type='AREA',location=(-1,-2,3));bpy.context.object.data.energy=120;bpy.context.object.data.size=3
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.filepath=str(out/'Rig-Vorschau.png');bpy.ops.render.render(write_still=True)
