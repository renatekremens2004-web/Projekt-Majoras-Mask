import bpy,sys,json,math
from pathlib import Path
from mathutils import Matrix,Vector
src,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(src/'source/TarantulaBase.fbx'));arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');o=next(o for o in bpy.data.objects if o.type=='MESH');bones=list(arm.data.bones);o.matrix_world=arm.matrix_world.copy();bpy.context.view_layer.update()
used=sorted({g.group for v in o.data.vertices for g in v.groups if g.weight>.001});names=[o.vertex_groups[j].name for j in used];bones=[b for b in bones if b.name in names];print('DEFORM BONES',len(bones),[b.name for b in bones],flush=True)
# Bind-space geometry; fixed native lengths and source rig are retained.
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));pts=[C@o.matrix_world@v.co for v in o.data.vertices];low=min(p.y for p in pts);center=Vector(((min(p.x for p in pts)+max(p.x for p in pts))/2,low,(min(p.z for p in pts)+max(p.z for p in pts))/2));span=max(max(p.x for p in pts)-min(p.x for p in pts),max(p.z for p in pts)-min(p.z for p in pts));scale=330*16/span
N=Matrix.Diagonal((scale,scale,scale,1))@Matrix.Translation(-center)@C
faces=[];o.data.calc_loop_triangles()
for tri in o.data.loop_triangles:
 corners=[]
 for li in tri.loops:
  v=o.data.vertices[o.data.loops[li].vertex_index];p=N@o.matrix_world@v.co;n=C.to_3x3()@o.matrix_world.to_3x3().inverted().transposed()@o.data.corner_normals[li].vector;n.normalize();w=[0.]*len(bones)
  for g in v.groups:
   name=o.vertex_groups[g.group].name
   for j,b in enumerate(bones):
    if name==b.name:w[j]=g.weight
  if not any(w):w[0]=1
  uv=o.data.uv_layers.active.data[li].uv;corners.append([uv.x,1-uv.y,*p,*n,*w])
 faces.append(corners)
clips={};arm.animation_data_create()
for mode in ('idle','walk','rear','bite','die'):
 action=next(a for a in bpy.data.actions if '|'+mode+'|'in a.name);arm.animation_data.action=action;first,last=action.frame_range;count={'idle':32,'walk':16,'rear':24,'bite':20,'die':32}[mode];poses=[]
 for j in range(count):
  f=first+(last-first)*(j/count if mode in('idle','walk')else j/(count-1));bpy.context.scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();pose=[]
  for bone in bones:
   m=N@arm.matrix_world@arm.pose.bones[bone.name].matrix@bone.matrix_local.inverted()@arm.matrix_world.inverted()@N.inverted();pose.append([list(row)for row in m])
  poses.append(pose)
 clips[mode]=poses
(out/'source.json').write_text(json.dumps({'triangles':faces,'bones':[b.name for b in bones],'clips':clips,'spanWorld':330,'sourceTriangles':len(faces)}))
# Retain the corrected source rig for inspection.
arm.animation_data.action=next(a for a in bpy.data.actions if '|idle|'in a.name);bpy.context.scene.frame_set(1)
tex=bpy.data.images.load(str(src/'textures/Trantula_1.png'))
for m in o.data.materials:
 m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');im=m.node_tree.nodes.new('ShaderNodeTexImage');im.image=tex;m.node_tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Tarantula-Rig.blend'))
print('EXPORT',len(faces),len(bones),flush=True)
