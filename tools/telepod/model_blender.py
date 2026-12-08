"""Editable Blender companion for the purpose-built N64 Telepod geometry."""
import bpy,json,sys
from pathlib import Path
from mathutils import Matrix
root=Path(sys.argv[-1]);data=json.loads((root/'pod.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
materials={}
for name,color in data['palette'].items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*[x/255 for x in color],1);materials[name]=m
objects={}
for bone in range(7):
 tris=[(name,t)for name,t in data['triangles']if t[0][8]==bone];verts=[];faces=[]
 for name,t in tris:
  at=len(verts);verts.extend((p[2]/16,-p[4]/16,p[3]/16)for p in t);faces.append((at,at+1,at+2))
 mesh=bpy.data.meshes.new('Telepod part '+str(bone));mesh.from_pydata(verts,[],faces);mesh.update()
 obj=bpy.data.objects.new(['Hull and ribs','Curved door','Dome','Hinges','Piston','Cable','Base'][bone],mesh);bpy.context.collection.objects.link(obj);objects[bone]=obj
 names=list(materials)
 for name in names:mesh.materials.append(materials[name])
 for poly,(name,t)in zip(mesh.polygons,tris):poly.material_index=names.index(name);poly.use_smooth=True
 # Transfer continuous analytic normals instead of smoothing across hard bevels.
 mesh.normals_split_custom_set([(p[5],-p[7],p[6])for _,t in tris for p in t])
B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
for j,poses in enumerate(data['poses']):
 m=Matrix(poses[1]);m.translation/=16;m=B@m@B.inverted();obj=objects[1];obj.matrix_world=m
 obj.keyframe_insert(data_path='location',frame=j+1);obj.keyframe_insert(data_path='rotation_euler',frame=j+1)
s=bpy.context.scene;s.frame_start=1;s.frame_end=49;s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'telepod-n64.blend'),compress=True)
