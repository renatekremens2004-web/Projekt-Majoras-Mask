"""Rig the supplied Patrick OBJ on its own proportions, with five animation sets."""
import bpy,sys,math,json,shutil
from pathlib import Path
from mathutils import Vector,Matrix
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
for image in src.glob('*.png'):shutil.copy2(image,out/image.name)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=str(src/'patrick.obj'),forward_axis='Y',up_axis='Z')
obs=[o for o in bpy.data.objects if o.type=='MESH'];names=['body','head','arm_L','arm_R','leg_L','leg_R'];parents=[-1,0,0,0,0,0];factor=90/(2.901991-.001457)
pivots=[(0,1.0,0),(0,1.5,0),(.62,1.25,0),(-.62,1.25,0),(.35,.52,0),(-.35,.52,0)];C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
# OBJ is Y-up; Blender is Z-up. The native export returns to the source orientation.
for ob in obs:
 for v in ob.data.vertices:
  x,y,z=v.co;v.co=Vector((x,-z,y-.001457))*factor
 for n in names:ob.vertex_groups.new(name=n)
 for v in ob.data.vertices:
  x,y,z=C@v.co;xx=x/factor;yy=z if False else y/factor
  j=(4 if xx>0 else 5)if yy<.56 else (2 if xx>0 else 3)if abs(xx)>.65 and yy<1.85 else 1 if yy>1.65 else 0
  ob.vertex_groups[names[j]].add([v.index],1,'REPLACE')
arm=bpy.data.armatures.new('PatrickSkeleton');rig=bpy.data.objects.new('PatrickRig',arm);bpy.context.collection.objects.link(rig);rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
for j,n in enumerate(names):
 b=arm.edit_bones.new(n);p=Vector(pivots[j])*factor;b.head=C.inverted()@p;b.tail=b.head+Vector((0,0,4))
 if parents[j]>=0:b.parent=arm.edit_bones[names[parents[j]]]
bpy.ops.object.mode_set(mode='OBJECT');parts=[]
for ob in obs:
 mod=ob.modifiers.new('PatrickSkeleton','ARMATURE');mod.object=rig;ob.parent=rig;ob.data.calc_loop_triangles();trisBy={};uv=ob.data.uv_layers.active
 for tri in ob.data.loop_triangles:
  mat=ob.data.materials[tri.material_index];tex=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'and n.image);texture=Path(tex.filepath).name
  if texture not in trisBy:
   trisBy[texture]=[]
   for node in mat.node_tree.nodes:
    if node.type=='TEX_IMAGE':node.image=bpy.data.images.load(str(out/texture),check_existing=True)
  corners=[]
  for li in tri.loops:
   v=ob.data.vertices[ob.data.loops[li].vertex_index];p=C@v.co;n=C@ob.data.loops[li].normal;st=uv.data[li].uv;w=[0]*6
   for g in v.groups:w[g.group]=g.weight
   corners.append([st.x,1-st.y,p.x*16,p.y*16,p.z*16,n.x,n.y,n.z,*w])
  trisBy[texture].append(corners)
 parts +=[{'texture':t,'triangles':tr}for t,tr in trisBy.items()]
rig.animation_data_create();animations={}
for mode in ['Idle','Walk','Talk','Flail','Leap']:
 action=bpy.data.actions.new(mode);action.use_fake_user=True;rig.animation_data.action=action;poses=[]
 for frame in range(64):
  t=frame*math.tau/64;wave=math.sin(t);mats=[]
  for j,n in enumerate(names):
   M=Matrix.Identity(4);angle=0;axis='X'
   if j==0:
    bob=1.5*math.sin(2*t) if mode=='Walk'else .35*wave
    M=Matrix.Translation((0,bob,0))@Matrix.Translation((0,35,0))@Matrix.Rotation(.025*wave if mode=='Walk'else .008*wave,4,'Z')@Matrix.Rotation(.025 if mode=='Walk'else 0,4,'X')@Matrix.Translation((0,-35,0))
   if j==1:angle=.025*wave
   if j in(2,3):axis='Z';angle=(-1 if j==2 else 1)*.52
   if mode=='Walk'and j in(4,5):angle=(1 if j==4 else -1)*.5*wave
   if mode=='Talk'and j in(2,3):angle+=(1 if j==2 else -1)*(.18+.14*wave)
   if mode in('Flail','Leap')and j in(2,3):angle=(1 if j==2 else -1)*(.7+.24*wave)
   if mode in('Flail','Leap')and j in(4,5):angle=(1 if j==4 else -1)*(.35+.25*wave)
   if j:
    p=Vector(pivots[j])*factor;rotation=Matrix.Rotation(angle,4,axis)
    if mode=='Walk'and j in(2,3):rotation=rotation@Matrix.Rotation((1 if j==2 else -1)*.24*wave,4,'X')
    M=Matrix.Translation(p)@rotation@Matrix.Translation(-p)
   if parents[j]>=0:M=mats[parents[j]]@M
   mats.append(M);pb=rig.pose.bones[n];pb.matrix=C.inverted()@M@C@pb.bone.matrix_local;pb.keyframe_insert('location',frame=frame+1);pb.keyframe_insert('rotation_quaternion',frame=frame+1);pb.keyframe_insert('rotation_euler',frame=frame+1)
  native=[]
  for M in mats:
   m=M.copy();m.translation*=16;native.append([list(row)for row in m])
  poses.append(native)
 animations[mode]=poses
 track=rig.animation_data.nla_tracks.new();track.strips.new(mode,1,action);track.mute=True
rig.animation_data.action=bpy.data.actions['Idle'];s=bpy.context.scene;s.frame_start=1;s.frame_end=64;s.frame_set(1)
(out/'rigged.json').write_text(json.dumps({'parts':parts,'bones':names,'animations':animations,'framesPerAnimation':64,'heightWorld':90,'sourceTriangles':sum(len(p['triangles'])for p in parts)}))
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'Patrick-Rig.blend'));bpy.ops.export_scene.gltf(filepath=str(out/'Patrick-Rig.glb'),export_format='GLB',export_animations=True)
bpy.ops.object.camera_add(location=(140,-245,130));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=130;s.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-100,-150,170));bpy.context.object.data.energy=90000;bpy.context.object.data.size=150;s.world=bpy.data.worlds.new('World');s.world.color=(.2,.2,.2);s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=720;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.filepath=str(out/'Patrick-Rig.png');bpy.ops.render.render(write_still=True)
