"""A fast alternating eight-leg IK gait on the user's original spider rig and mesh."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Matrix,Vector
blend,source,out=map(Path,sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.open_mainfile(filepath=str(blend));arm=bpy.data.objects['Spider'];arm.animation_data_clear()
for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
feet=[('5'+suffix+side+'.IK',j+(0 if side=='.L'else 1))for side in('.L','.R')for j,suffix in enumerate(('','.001','.002','.003'))]
base={name:arm.data.bones[name].matrix_local.copy()for name,j in feet};poses=[]
for f in range(24):
 phase=2*math.pi*f/24
 for name,j in feet:
  a=phase+(j%2)*math.pi;pos=base[name].copy();pos.translation+=Vector((0,.82*math.cos(a),.34*max(0,math.sin(a))));arm.pose.bones[name].matrix=pos
 bpy.context.view_layer.update();pose=[]
 for bone in arm.data.bones:
  m=arm.matrix_world@arm.pose.bones[bone.name].matrix@bone.matrix_local.inverted()@arm.matrix_world.inverted();pose.append([list(r)for r in m])
 poses.append(pose)
s=json.loads(source.read_text());s['poses']=poses;s['action']='Alternating eight-leg IK crawl on supplied original rig';s['sourceClipPreservedInOriginal']=True;s['gaitFrames']=24;s['gaitStrideSourceUnits']=1.64;s['gaitLiftSourceUnits']=.34
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(s));print('GAIT',len(poses),[x[0]for x in feet],flush=True)
