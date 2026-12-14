import bpy,sys,struct,json,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.kdtree import KDTree
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else [];P=Path(args[0])if args else Path('/tmp/model-check');OUT=Path(args[1])if len(args)>1 else Path('/tmp/pyro-port');OUT.mkdir(parents=True,exist_ok=True);r=(P/'extracted/models/fn_pyrocynical.mdl').read_bytes();v=(P/'extracted/models/fn_pyrocynical.vvd').read_bytes();u=lambda a:struct.unpack_from('<I',r,a)[0];name=lambda a:r[a:].split(b'\0')[0].decode()
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=str(P/'converted/character.obj'),forward_axis='Y',up_axis='Z')
objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object
names=[];parents=[];world=[]
for j in range(u(156)):
 at=u(160)+j*216;n=name(at+u(at));parent=struct.unpack_from('<i',r,at+4)[0];pos=Vector(struct.unpack_from('<3f',r,at+32));q=struct.unpack_from('<4f',r,at+44);local=Matrix.Translation(pos)@Quaternion((q[3],*q[:3])).to_matrix().to_4x4();names.append(n);parents.append(parent);world.append(world[parent]@local if parent>=0 else local)
kt=KDTree(struct.unpack_from('<I',v,16)[0]);weights=[]
for j in range(struct.unpack_from('<I',v,16)[0]):
 at=64+j*48;w=struct.unpack_from('<3f',v,at);ids=v[at+12:at+15];n=v[at+15];xyz=struct.unpack_from('<3f',v,at+16);kt.insert(xyz,j);weights.append(list(zip(ids[:n],w[:n])))
kt.balance()
for n in names:o.vertex_groups.new(name=n)
for vert in o.data.vertices:
 _,j,d=kt.find(vert.co);assert d<.005,d
 for b,w in weights[j]:
  if w>0:o.vertex_groups[b].add([vert.index],w,'REPLACE')
mod=o.modifiers.new('N64 reduction','DECIMATE');mod.ratio=1100/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.ops.object.armature_add();arm=bpy.context.object;arm.name='Pyrocynical_Source_Rig';bpy.ops.object.mode_set(mode='EDIT');arm.data.edit_bones.remove(arm.data.edit_bones[0]);eb=[]
for j,n in enumerate(names):
 b=arm.data.edit_bones.new(n);b.matrix=world[j];b.length=2
 if parents[j]>=0:b.parent=eb[parents[j]]
 eb.append(b)
bpy.ops.object.mode_set(mode='OBJECT');mod=o.modifiers.new('Original source weights','ARMATURE');mod.object=arm
# Source eyes require an iris shader. Bake the supplied iris image into the eye material.
for mat in o.data.materials:
 if mat and mat.use_nodes and 'eyeball' in mat.name:
  for node in mat.node_tree.nodes:
   if node.type=='TEX_IMAGE':node.image=bpy.data.images.load(str(P/'converted/pupil_l.png'),check_existing=True)
for mi,mat in enumerate(o.data.materials):
 if mat and 'eyeball' in mat.name:
  polys=[p for p in o.data.polygons if p.material_index==mi];vs=[o.data.vertices[j].co for p in polys for j in p.vertices]
  xmin,xmax=min(v.x for v in vs),max(v.x for v in vs);zmin,zmax=min(v.z for v in vs),max(v.z for v in vs)
  for p in polys:
   for loop in p.loop_indices:
    co=o.data.vertices[o.data.loops[loop].vertex_index].co;o.data.uv_layers.active.data[loop].uv=((co.x-xmin)/(xmax-xmin),(co.z-zmin)/(zmax-zmin))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'brundle-labor'));import bake_native;bake_native.TEXTURE_SIZE=64;from bake_native import bake
frames=[];rig_poses=[]
for f in range(16):
 t=(f%8)*math.tau/8
 walking=f>=8
 for b in arm.pose.bones:b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion()
 for n in ('L_UpperArm','R_UpperArm'):
  j=names.index(n);axis=arm.data.bones[n].matrix_local.to_3x3().inverted()@Vector((0,1,0));arm.pose.bones[n].rotation_quaternion=Quaternion(axis,math.radians(52)*(1 if n.startswith('L')else-1))
 arm.pose.bones[names[2]].rotation_quaternion=Quaternion((0,1,0),math.radians(1.2)*math.sin(t))
 arm.pose.bones[names[5]].rotation_quaternion=Quaternion((1,0,0),math.radians(4 if walking else 12)*math.sin(t))
 if walking:
  for side,sign in(('L',1),('R',-1)):
   wave=math.sin(t)*sign;hip=math.radians(20)*wave;knee=math.radians(26)*max(0,-wave)
   for n,angle in((side+'_Thigh',hip),(side+'_Calf',knee),(side+'_Paw',-hip-knee)):
    axis=arm.data.bones[n].matrix_local.to_3x3().inverted()@Vector((1,0,0));arm.pose.bones[n].rotation_quaternion=Quaternion(axis,angle)
   n=side+'_UpperArm';axis=arm.data.bones[n].matrix_local.to_3x3().inverted()@Vector((1,0,0));arm.pose.bones[n].rotation_quaternion=Quaternion(axis,-math.radians(12)*wave)@arm.pose.bones[n].rotation_quaternion

 rig_poses.append({b.name:b.rotation_quaternion.copy() for b in arm.pose.bones})
 bpy.context.view_layer.update();graph=bpy.context.evaluated_depsgraph_get();g=bake([o],graph,units=1,quantize=False)
 ev=o.evaluated_get(graph);me=ev.to_mesh();me.calc_loop_triangles();normmat=ev.matrix_world.to_3x3().inverted().transposed()
 for (_,corners),tri in zip(g['faces'],me.loop_triangles):
  for vert,loop in zip(corners,tri.loops):
   normal=(normmat@me.corner_normals[loop].vector).normalized();vert.extend([round(normal[0]*127)&255,round(normal[2]*127)&255,round(-normal[1]*127)&255])
 ev.to_mesh_clear();frames.append(g)
height=max(v[1]for _,t in frames[0]['faces']for v in t)-min(v[1]for _,t in frames[0]['faces']for v in t);scale=58*16/height
# Preserve normals separately for native room lighting.
for g in frames:
 floor=min(v[1]for _,tr in g['faces']for v in tr)
 for _,tri in g['faces']:
  for v in tri:v[:3]=[round((q-(floor if j==1 else 0))*scale)for j,q in enumerate(v[:3])]
(OUT/'frames.json').write_text(json.dumps(frames,separators=(',',':')))
arm.animation_data_create()
actions=[]
for label,start in (('Stand und Kopfbewegung',0),('Laufen und Armschwung',8)):
 action=bpy.data.actions.new(label);action.use_fake_user=True;arm.animation_data.action=action;actions.append(action)
 for key in range(9):
  for bone in arm.pose.bones:
   bone.rotation_quaternion=rig_poses[start+(key%8)][bone.name]
   bone.keyframe_insert('rotation_quaternion',frame=1+key*4,group=bone.name)
 for curve in action.fcurves:
  for key in curve.keyframe_points:key.interpolation='LINEAR'
  curve.modifiers.new('CYCLES')
arm.animation_data.action=actions[0];bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=32;bpy.context.scene.frame_set(1)
for im in bpy.data.images:
 if im.source=='FILE':im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Pyrocynical-N64.blend'))
print('RESULT',len(frames[0]['faces']),height,scale)
