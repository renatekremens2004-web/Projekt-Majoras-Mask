"""Reduce supplied assets, retain mechanical object animation, export frozen geometry."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector,Matrix
sourcepod=Path(sys.argv[-3]);sourcefly=Path(sys.argv[-2]);out=Path(sys.argv[-1]);out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(sourcepod),load_ui=False,use_scripts=False)
s=bpy.context.scene
objs=[bpy.data.objects[n]for n in ['01','02','03','04','05','06','Sphere']]
for o,target in zip(objs,[2400,600,700,60,100,40,70]):
 bpy.context.view_layer.objects.active=o;o.select_set(True);o.data.calc_loop_triangles();m=o.modifiers.new('N64 reduction','DECIMATE');m.ratio=min(1,target/len(o.data.loop_triangles));bpy.ops.object.modifier_apply(modifier=m.name);o.select_set(False)
# Source Z-up -> game Y-up. Model coords are in sixteenths of game units.
# Source's door is on negative Y, mapped to positive local game Z.
scale=80/5.9503378868
B=Matrix(((scale*16,0,0,0),(0,0,scale*16,0),(0,-scale*16,0,0),(0,0,0,1)))
s.frame_set(1);bpy.context.view_layer.update();rest=[o.matrix_world.copy()for o in objs]
tri=[];palette={}
for bone,o in enumerate(objs):
 o.data.calc_loop_triangles()
 for t in o.data.loop_triangles:
  mat=o.data.materials[t.material_index];color=tuple(mat.diffuse_color[:3]);name=mat.name
  palette[name]=[max(0,min(255,round(v*255)))for v in color]
  corners=[]
  for idx in t.vertices:
   v=B@rest[bone]@o.data.vertices[idx].co;n=((B@rest[bone]).to_3x3().inverted().transposed()@o.data.vertices[idx].normal).normalized();corners.append([0.25,0.25,*v,*n,bone])
  tri.append([name,corners])
poses=[]
for j in range(49):
 s.frame_set(round(1+59*j/48));bpy.context.view_layer.update();pose=[]
 for bone,o in enumerate(objs):
  m=B@o.matrix_world@rest[bone].inverted()@B.inverted();pose.append([list(row)for row in m])
 poses.append(pose)
(out/'pod.json').write_text(json.dumps({'triangles':tri,'palette':palette,'poses':poses}))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'telepod-reduced.blend'),compress=True)
# The textured photogrammetry asset was imported explicitly by the inspection script.
import xml.etree.ElementTree as E
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
r=E.parse(str(sourcefly)).getroot();n={'c':r.tag.split('}')[0][1:]};g=r.find('.//c:geometry/c:mesh',n)
sources={}
for s in g.findall('c:source',n):
 stride=int(s.find('.//c:accessor',n).get('stride'));v=list(map(float,s.find('c:float_array',n).text.split()));sources[s.get('id')]=[v[i:i+stride]for i in range(0,len(v),stride)]
vs=sources['20181025f-positions'];tri=g.find('c:triangles',n);idx=list(map(int,tri.find('c:p',n).text.split()));faces=[idx[i:i+9:3]for i in range(0,len(idx),9)]
# DAE Y-up to Blender Z-up.
verts=[(x,-z,y)for x,y,z in vs];m=bpy.data.meshes.new('TelepodScan');m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new('TelepodScan',m);bpy.context.collection.objects.link(o)
u=m.uv_layers.new();uv=sources['20181025f-UVs']
for j,p in enumerate(m.polygons):
 for k,l in enumerate(p.loop_indices):u.data[l].uv=uv[idx[j*9+k*3+2]][:2]
mat=bpy.data.materials.new('ScanTexture');mat.use_nodes=True;tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(sourcefly.with_suffix('.jpg')));mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);m.materials.append(mat)
o=bpy.data.objects['TelepodScan'];bpy.context.view_layer.objects.active=o;o.select_set(True);o.data.calc_loop_triangles();m=o.modifiers.new('N64 reduction','DECIMATE');m.ratio=1500/len(o.data.loop_triangles);bpy.ops.object.modifier_apply(modifier=m.name)
# Recenter, max dimension 66 game units; keep the scanned corpse flat on its base.
coords=[v.co for v in o.data.vertices];lo=Vector([min(v[k]for v in coords)for k in range(3)]);hi=Vector([max(v[k]for v in coords)for k in range(3)]);c=(lo+hi)/2;c.z=lo.z;scale=52/max(hi-lo);tri=[];o.data.calc_loop_triangles();uv=o.data.uv_layers.active
for t in o.data.loop_triangles:
 corners=[]
 for idx,loop in zip(t.vertices,t.loops):
  v=(o.data.vertices[idx].co-c)*scale*16;n=o.data.vertices[idx].normal;u=uv.data[loop].uv
  corners.append([u.x,1-u.y,v.x,v.z,-v.y,n.x,n.z,-n.y,7])
 tri.append(['Fly',corners])
(out/'fly.json').write_text(json.dumps({'triangles':tri,'bounds':[[min(p[k]for _,t in tri for p in t),max(p[k]for _,t in tri for p in t)]for k in range(2,5)]}))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'brundle-reduced.blend'),compress=True)
print('BAKED',len(tri),'fly triangles')
