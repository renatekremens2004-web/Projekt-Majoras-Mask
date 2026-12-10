import bpy,sys,json
from pathlib import Path
from mathutils import Vector
root,label=sys.argv[sys.argv.index('--')+1:];root=Path(root);out=root/label;bpy.ops.wm.open_mainfile(filepath=str(out/'imported.blend'))
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');objs=[o for o in bpy.data.objects if o.type=='MESH'and len(o.data.vertices)>100];bones=list(arm.data.bones)
pattern={'granny':'Walk2','anaconda':'f_walk','spider':'spider.walk'}[label];action=next(a for a in bpy.data.actions if pattern in a.name and ('SpiderHub' in a.name if label=='granny' else True));arm.animation_data_create();arm.animation_data.action=action
if label=='granny':
 tex=bpy.data.images.load(str(out/'textures/T_Spider_02_D2.png'))
 for o in objs:
  for m in o.data.materials:
   m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');im=m.node_tree.nodes.new('ShaderNodeTexImage');im.image=tex;m.node_tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])
materials={};faces=[]
for o in objs:
 for m in o.data.materials:
  path=out/(m.name+'.png');im=next((n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE'and n.image),None)if m.use_nodes else None
  if im:im.save_render(str(path))
  else:
   c=m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value if m.use_nodes else m.diffuse_color
   im=bpy.data.images.new(m.name+'_swatch',width=4,height=4);im.pixels=list(c)*16;im.filepath_raw=str(path);im.file_format='PNG';im.save()
  materials[m.name]=str(path)
 o.data.calc_loop_triangles()
 for tri in o.data.loop_triangles:
  face=[]
  for li in tri.loops:
   v=o.data.vertices[o.data.loops[li].vertex_index];p=o.matrix_world@v.co;n=o.matrix_world.to_3x3().inverted().transposed()@o.data.loops[li].normal;n.normalize();w=[0.]*len(bones)
   for g in v.groups:
    name=o.vertex_groups[g.group].name
    if name in arm.data.bones:w[bones.index(arm.data.bones[name])]=g.weight
   if not any(w):w[0]=1
   uv=o.data.uv_layers.active.data[li].uv if o.data.uv_layers.active else Vector((.5,.5));face.append([list(p),list(n),list(uv),w])
  faces.append([o.data.materials[tri.material_index].name,face])
poses=[];first,last=action.frame_range
for j in range(24):
 f=first+(last-first)*j/24;bpy.context.scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();pose=[]
 for bone in bones:
  m=arm.matrix_world@arm.pose.bones[bone.name].matrix@bone.matrix_local.inverted()@arm.matrix_world.inverted();pose.append([list(r)for r in m])
 poses.append(pose)
(out/'source.json').write_text(json.dumps(dict(triangles=faces,poses=poses,bones=[b.name for b in bones],materials=materials,action=action.name)));print(label,len(faces),len(bones),action.name,flush=True)
