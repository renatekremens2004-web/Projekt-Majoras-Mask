"""Transfer supplied dance motion onto Wizrobe's original limb hierarchy."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Matrix,Euler,Vector
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
native=json.loads((src/'audit/native-skeleton.json').read_text());ref=native['animations']['Idle'][0];parents=native['parents'];C=Matrix(((1,0,0),(0,0,1),(0,-1,0)))
names={0:'Pelvis',1:'Spine1',2:'L UpperArm',3:'L Forearm',4:'L Hand',5:'R UpperArm',6:'R Forearm',7:'R Hand',9:'Neck',10:'Head',13:'L Thigh',14:'L Calf',15:'L Foot',16:'R Thigh',17:'R Calf',18:'R Foot'}
rest=[]
for j in range(19):
 r=Euler([v*math.pi/32768 for v in ref[j+1]],'XYZ').to_matrix();rest.append(rest[parents[j]]@r if parents[j]>=0 else r)
clips={};audit=[]
for label,pattern in [('Floss','dance_m_flossing_40f.fbx'),('Hype','dance_hype_100f.fbx'),('Riverdance','dance_riverdance_60f.fbx')]:
 f=next(src.rglob(pattern));bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f));rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');action=rig.animation_data.action;first,last=map(round,action.frame_range);bpy.context.scene.frame_set(first);bpy.context.view_layer.update()
 refs={j:(rig.matrix_world@rig.pose.bones['bip '+name].matrix).to_3x3().normalized()for j,name in names.items()};root0=(rig.matrix_world@rig.pose.bones['bip Pelvis'].matrix).translation.copy();head=(rig.matrix_world@rig.pose.bones['bip Head'].matrix).translation;factor=4000/max(.01,(head-root0).length)
 frames=[]
 for fr in range(first,last):
  bpy.context.scene.frame_set(fr);bpy.context.view_layer.update();world=[];pose=[list(ref[0])]
  for j in range(19):
   if j in names:
    source=(rig.matrix_world@rig.pose.bones['bip '+names[j]].matrix).to_3x3().normalized();delta=C@(source@refs[j].inverted())@C.inverted();target=delta@rest[j]
   else:
    local=Euler([v*math.pi/32768 for v in ref[j+1]],'XYZ').to_matrix();target=world[parents[j]]@local if parents[j]>=0 else local
   world.append(target);local=world[parents[j]].inverted()@target if parents[j]>=0 else target;e=local.to_euler('XYZ');pose.append([((round(v*32768/math.pi)+32768)%65536)-32768 for v in e])
  root=(rig.matrix_world@rig.pose.bones['bip Pelvis'].matrix).translation-root0;root=C@root*factor
  pose[0]=[ref[0][0]+round(max(-250,min(250,root.x))),ref[0][1]+round(max(-250,min(450,root.y))),ref[0][2]+round(max(-250,min(250,root.z)))]
  frames.append(pose)
 clips[label]=frames;audit.append({'clip':label,'source':f.name,'sourceAction':action.name,'frames':len(frames),'mappedLimbs':len(names),'sourceBones':len(rig.pose.bones)})
clips['NativeDance']=native['animations']['Dance'];(out/'clips.json').write_text(json.dumps(clips));(out/'retarget-audit.json').write_text(json.dumps(audit,indent=2));print(json.dumps(audit))
