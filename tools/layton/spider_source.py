import bpy,json,sys
from pathlib import Path
from mathutils import Matrix
blend,out=map(Path,sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.open_mainfile(filepath=str(blend))
arm=bpy.data.objects['Spider'];obj=bpy.data.objects['Cube.000'];bones=list(arm.data.bones)
# Preserve supplied spider only; the .blend also contains a demonstration stage.
print('MATRIX',obj.matrix_world,arm.matrix_world,flush=True)
for m in obj.data.materials:
 print('MAT',m.name,[(n.type,n.image.filepath if n.type=='TEX_IMAGE' and n.image else '')for n in m.node_tree.nodes]if m.use_nodes else '',flush=True)
print('MODS',[(m.name,m.type)for m in obj.modifiers],flush=True)
# Mesh vertices are in armature rest coordinates. Animation includes original IK evaluation.
faces=[];obj.data.calc_loop_triangles()
for t in obj.data.loop_triangles:
 f=[]
 for li in t.loops:
  v=obj.data.vertices[obj.data.loops[li].vertex_index];p=obj.matrix_world@v.co;n=obj.matrix_world.to_3x3()@obj.data.loops[li].normal
  weights=[0.]*len(bones)
  for g in v.groups:
   name=obj.vertex_groups[g.group].name
   if name in arm.data.bones:weights[bones.index(arm.data.bones[name])]=g.weight
  uv=obj.data.uv_layers.active.data[li].uv;f.append([list(p),list(n),list(uv),weights])
 faces.append([t.material_index,f])
poses=[]
for frame in range(0,251,5):
 bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();pose=[]
 for bone in bones:
  mat=arm.matrix_world@arm.pose.bones[bone.name].matrix@bone.matrix_local.inverted()@arm.matrix_world.inverted()
  pose.append([list(row)for row in mat])
 poses.append(pose)
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps({'triangles':faces,'poses':poses,'bones':[b.name for b in bones]}));print('RESULT',len(faces),len(poses),flush=True)
