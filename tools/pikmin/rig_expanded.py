"""Rig the supplied ten Pikmin; preserve proportions and each original texture."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
source,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True);export=[]
sets=[(3,[(-.375,'Red'),(0,'Blue'),(.375,'Yellow')]),(0,[(-.1875,'Ice'),(.1875,'Glow')]),(1,[(-.1875,'Rock'),(.1875,'Pink')]),(2,[(-.375,'Mushroom'),(-.015625,'White'),(.34375,'Purple')])]
names=['body','head','arm_L','arm_R','leg_L','leg_R','stem','leaf'];parents=[-1,0,0,0,0,0,1,6];C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
bpy.ops.wm.read_factory_settings(use_empty=True)
for setId,characters in sets:
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(source/str(setId)/'source/model.gltf'));objects=[o for o in set(bpy.data.objects)-before if o.type=='MESH'];clusters=[[]for q in characters]
 for ob in objects:
  pts=[ob.matrix_world@v.co for v in ob.data.vertices];cx=sum(p.x for p in pts)/len(pts);idx=min(range(len(characters)),key=lambda j:abs(cx-characters[j][0]));clusters[idx].append(ob)
 for idx,((cx,key),objs)in enumerate(zip(characters,clusters)):
  parts=[];height=max((ob.matrix_world@v.co).z for ob in objs for v in ob.data.vertices);factor=8/height*16
  pivots=[(0,0,.16),(0,0,.28),(.065,0,.26),(-.065,0,.26),(.03,0,.125),(-.03,0,.125),(0,0,.43),(.05,0,.75)]
  if key=='Purple':pivots[2]=(.1,0,.26);pivots[3]=(-.1,0,.26);pivots[4]=(.055,0,.125);pivots[5]=(-.055,0,.125)
  if key=='Pink':pivots[6]=(.025,.025,.2);pivots[7]=(-.025,.025,.2);parentsNow=[-1,0,0,0,0,0,0,0]
  else:parentsNow=parents
  for ob in objs:
   world=ob.matrix_world.copy();nm=world.to_3x3().inverted().transposed();part=ob.name.split('.')[0];ob.parent=None;ob.matrix_world.identity()
   for v in ob.data.vertices:v.co=world@v.co-Vector((cx,0,0))
   mean=sum((v.co.z for v in ob.data.vertices))/len(ob.data.vertices);mx=sum(v.co.x for v in ob.data.vertices)/len(ob.data.vertices)
   if key=='Pink'and part=='plane':bone=6 if mx>0 else 7
   elif part=='Leaf':bone=7
   elif part.startswith('Face')or part.startswith('Head'):bone=1
   elif part in('Body','sphere'):bone=0
   elif mean<.12:bone=4 if mx>0 else 5
   else:bone=2 if mx>0 else 3
   mat=ob.data.materials[0];tex=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'and n.image);texture=out/(key+'-'+tex.name.split('.')[0]+'.png');tex.filepath_raw=str(texture);tex.file_format='PNG';tex.save()
   for name in names:ob.vertex_groups.new(name=name)
   for v in ob.data.vertices:
    j=6 if part.startswith('Head')and v.co.z>.46 and key!='Pink'else bone;ob.vertex_groups[names[j]].add([v.index],1,'REPLACE')
   ob.data.calc_loop_triangles();tris=[];uv=ob.data.uv_layers.active
   for tri in ob.data.loop_triangles:
    corners=[]
    for li in tri.loops:
     v=ob.data.vertices[ob.data.loops[li].vertex_index];p=v.co;n=nm@ob.data.loops[li].normal;st=uv.data[li].uv;w=[0]*8
     for g in v.groups:w[g.group]=g.weight
     corners.append([st.x,1-st.y,p.x*factor,p.z*factor,-p.y*factor,n.x,n.z,-n.y,*w])
    tris.append(corners)
    if part in('Leaf','plane')or len(ob.data.vertices)<=8:tris.append(list(reversed(corners)))
   parts.append({'texture':texture.name,'triangles':tris})
  arm=bpy.data.armatures.new(key+'Skeleton');rig=bpy.data.objects.new(key+'PikminRig',arm);bpy.context.collection.objects.link(rig);rig.location.x=len(export)*.4;bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
  for j,name in enumerate(names):
   b=arm.edit_bones.new(name);b.head=pivots[j];b.tail=Vector(pivots[j])+Vector((0,0,.04))
   if parentsNow[j]>=0:b.parent=arm.edit_bones[names[parentsNow[j]]]
  bpy.ops.object.mode_set(mode='OBJECT')
  for ob in objs:mod=ob.modifiers.new(key+'Skeleton','ARMATURE');mod.object=rig;ob.parent=rig;ob.location=(0,0,0)
  rig.animation_data_create();poses=[]
  for carrying in range(2):
   action=bpy.data.actions.new(key+('CarryWalk'if carrying else'Walk'));action.use_fake_user=True;rig.animation_data.action=action
   for frame in range(32):
    wave=math.sin(frame*math.tau/32)
    for j,name in enumerate(names):
     pb=rig.pose.bones[name];pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0);pb.location=(0,0,0)
     if j in(4,5):pb.rotation_euler.x=(1 if j==4 else -1)*.52*wave
     if j in(2,3):pb.rotation_euler.x=(-1.35+.06*wave)if carrying else(-1 if j==2 else 1)*.38*wave
     if j==1:pb.rotation_euler.y=.045*wave
     if key=='Pink'and j in(6,7):pb.rotation_euler.y=(1 if j==6 else-1)*(.35+1.05*math.sin(frame*math.tau/4))
     elif j==6:pb.rotation_euler.y=.09*wave
     elif j==7:pb.rotation_euler.x=.16*wave
     if j==0:pb.location.z=.006*abs(wave)
     pb.keyframe_insert('rotation_euler',frame=frame+1);pb.keyframe_insert('location',frame=frame+1)
    bpy.context.scene.frame_set(frame+1);bpy.context.view_layer.update();mat=[]
    for name in names:
     pb=rig.pose.bones[name];m=C@(pb.matrix@pb.bone.matrix_local.inverted())@C.inverted();m.translation*=factor;mat.append([list(row)for row in m])
    poses.append(mat)
   track=rig.animation_data.nla_tracks.new();track.name=action.name;track.strips.new(action.name,1,action);track.mute=True
  rig.animation_data.action=bpy.data.actions[key+'Walk'];export.append({'color':key,'parts':parts,'poses':poses,'bones':names,'parents':parentsNow,'heightWorld':8,'flying':key in('Pink','Glow')});bpy.ops.object.select_all(action='DESELECT')
(out/'rigged.json').write_text(json.dumps(export));bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=32;bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pikmin-Expanded.blend'));bpy.ops.export_scene.gltf(filepath=str(out/'Pikmin-Expanded.glb'),export_format='GLB',export_animations=True)
print('MODELS',[(m['color'],sum(len(p['triangles'])for p in m['parts']))for m in export])
