"""Preserve the supplied low-poly FF7 mesh/rig and add compact cyclic NPC clips."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(src/'TennaFF7.fbx'),use_anim=False)
o=next(x for x in bpy.context.scene.objects if x.type=='MESH');rig=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE')
# Source faces +X with arms along Y. Standard Blender front is -Y; MM front is +Z.
points=[o.matrix_world@v.co for v in o.data.vertices];low=min(v.z for v in points);high=max(v.z for v in points);center=Vector(((min(v.x for v in points)+max(v.x for v in points))/2,(min(v.y for v in points)+max(v.y for v in points))/2,low));scale=100/(high-low)
A=Matrix.Scale(scale,4)@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation(-center)
root=bpy.data.objects.new('Tenna_normalized_root',None);bpy.context.collection.objects.link(root)
for obj in [x for x in bpy.context.scene.objects if x!=root and x.parent is None]:
 world=obj.matrix_world.copy();obj.parent=root;obj.matrix_world=world
root.matrix_world=A;bpy.context.view_layer.update()
texture=bpy.data.images.load(str(src/'tenna_btl.png'),check_existing=True)
for mat in o.data.materials:
 mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();tex=nodes.new('ShaderNodeTexImage');tex.image=texture;tex.interpolation='Linear';tex.extension='EXTEND';bs=nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.9;bs.inputs['Specular IOR Level'].default_value=0;output=nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);mat.node_tree.links.new(bs.outputs['BSDF'],output.inputs['Surface'])
names=[g.name for g in o.vertex_groups if g.name in rig.data.bones];assert len(names)==18
# Match N64 rigid-joint deformation in both the editable preview and native export.
max_loss=0
for v in o.data.vertices:
 entries=[(g.weight,g.group)for g in v.groups if o.vertex_groups[g.group].name in names];assert entries
 weight,index=max(entries);max_loss=max(max_loss,1-weight)
 for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
 o.vertex_groups[index].add([v.index],1,'REPLACE')
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
# Bind geometry remains original and no decimator is used.
o.data.calc_loop_triangles();tris=[];uv=o.data.uv_layers.active;world=o.matrix_world;normal=world.to_3x3().inverted().transposed()
for tri in o.data.loop_triangles:
 corners=[]
 for li in tri.loops:
  v=o.data.vertices[o.data.loops[li].vertex_index];p=C@(world@v.co);n=(C.to_3x3()@(normal@o.data.corner_normals[li].vector)).normalized();t=uv.data[li].uv;group=max(v.groups,key=lambda g:g.weight);joint=names.index(o.vertex_groups[group.group].name)
  corners.append([t.x,1-t.y,*[k*16 for k in p],*n,*[int(j==joint)for j in range(len(names))]])
 tris.append(corners)
animations={};rig.animation_data_create()
def rot(name,angles):
 pb=rig.pose.bones[name];q=rig.data.bones[name].matrix_local.to_quaternion();r=Quaternion((1,0,0,0))
 for axis,angle in zip(((1,0,0),(0,1,0),(0,0,1)),angles):r=Quaternion(axis,angle)@r
 pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q.inverted()@r@q
for mode,count in [('Idle',48),('Walk',32),('Talk',48)]:
 action=bpy.data.actions.new(mode);action.use_fake_user=True;rig.animation_data.action=action;poses=[]
 for frame in range(count+1):
  t=(frame%count)*math.tau/count
  for pb in rig.pose.bones:pb.rotation_mode='QUATERNION';pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0)
  rot('Bone.001',(0,.012*math.sin(t),.012*math.sin(t)))
  rot('Bone.002',(.012*math.sin(t),0,0));rot('Bone.003',(0,.025*math.sin(t*2),.045*math.sin(t)))
  for side,shoulder,elbow,hand in [(1,'Bone.005','Bone.006','Bone.007'),(-1,'Bone.011','Bone.012','Bone.013')]:
   rot(shoulder,(side*.025*math.sin(t),.045+.035*math.sin(t+side),0));rot(elbow,(0,-.07,0))
   if mode=='Talk':
    rot(shoulder,(side*(.10+.08*math.sin(t)),.20+.14*math.sin(t+side),0));rot(elbow,(0,-.45-.18*math.sin(t+side),0));rot(hand,(0,0,side*.12*math.sin(t*2)))
   if mode=='Walk':rot(shoulder,(0,-side*.22*math.sin(t),0))
  if mode=='Walk':
   for side,hip,knee,ankle in [(1,'Bone.017','Bone.018','Bone.019'),(-1,'Bone.021','Bone.022','Bone.023')]:
    swing=side*math.sin(t);bend=.40*max(0,swing);rot(hip,(0,.30*swing,0));rot(knee,(0,-bend,0));rot(ankle,(0,-.30*swing+bend,0))
  if mode=='Walk':
   bpy.context.view_layer.update();W=rig.matrix_world;deltas={n:W@rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()@W.inverted() for n in names}
   floor=min((deltas[o.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name]@(o.matrix_world@v.co)).z for v in o.data.vertices)
   pb=rig.pose.bones['Bone'];pb.location=pb.bone.matrix_local.to_3x3().inverted()@W.to_3x3().inverted()@Vector((0,0,-floor))
  for n in names:pb=rig.pose.bones[n];pb.keyframe_insert('rotation_quaternion',frame=frame+1);pb.keyframe_insert('location',frame=frame+1)
  bpy.context.scene.frame_set(frame+1);bpy.context.view_layer.update()
  if frame<count:
   matrices=[]
   for n in names:
    pb=rig.pose.bones[n];m=C@rig.matrix_world@(pb.matrix@pb.bone.matrix_local.inverted())@rig.matrix_world.inverted()@C.inverted();m.translation*=16;matrices.append([list(row)for row in m])
   poses.append(matrices)
 for curve in action.fcurves:
  for key in curve.keyframe_points:key.interpolation='LINEAR'
  curve.modifiers.new('CYCLES')
 animations[mode]=poses
rig.animation_data.action=bpy.data.actions['Idle'];s=bpy.context.scene;s.render.fps=16;s.frame_start=1;s.frame_end=48;s.frame_set(1)
(out/'rigged.json').write_text(json.dumps({'name':'Tenna','parts':[{'texture':'tenna_btl.png','triangles':tris}],'bones':names,'parents':[rig.data.bones[n].parent.name if rig.data.bones[n].parent else None for n in names],'animations':animations,'heightWorld':100,'sourceTriangles':len(tris),'triangles':len(tris),'maxDominantWeightLoss':max_loss,'sourceRigRetained':True,'frontAxisNative':'+Z'}))
# Pack the source atlas so the .blend remains portable.
texture.pack();bpy.ops.wm.save_as_mainfile(filepath=str(out/'Tenna-N64.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'Tenna-N64.glb'),export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True)
# Studio preview is separate from gameplay; it uses the same rigid weights.
bpy.ops.object.camera_add(location=(155,-265,125));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,52))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=135;s.camera=cam
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.4));floor=bpy.context.object;mat=bpy.data.materials.new('StudioFloor');mat.diffuse_color=(.045,.055,.07,1);floor.data.materials.append(mat)
for loc,power,size in [((-90,-130,180),180000,120),((140,30,130),120000,100)]:
 bpy.ops.object.light_add(type='AREA',location=loc);light=bpy.context.object;light.data.energy=power;light.data.use_shadow=False;light.data.shape='DISK';light.data.size=size;light.rotation_euler=(Vector((0,0,50))-light.location).to_track_quat('-Z','Y').to_euler()
s.world=bpy.data.worlds.new('Studio');s.world.color=(.12,.12,.12);s.render.engine='BLENDER_EEVEE_NEXT';s.eevee.taa_render_samples=4;s.render.resolution_x=s.render.resolution_y=720;s.render.resolution_percentage=100;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'Tenna-Vorschau.png');bpy.ops.render.render(write_still=True)
# One contiguous animation showcase, cut only between the three explicitly named clips.
for mode,count in [('Idle',48),('Talk',48),('Walk',32)]:
 rig.animation_data.action=bpy.data.actions[mode];s.frame_start=1;s.frame_end=count;s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='MEDIUM';s.render.ffmpeg.ffmpeg_preset='GOOD';s.render.filepath=str(out/(mode+'.mp4'));bpy.ops.render.render(animation=True)
print('TENNA_READY',len(tris),len(names),max_loss)
