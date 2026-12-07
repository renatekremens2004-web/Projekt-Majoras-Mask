import bpy
from pathlib import Path
root=Path('/tmp/bond-study/variants');bpy.ops.wm.open_mainfile(filepath=str(root/'Joko-und-Klaas-Bond.blend'))
for name in ['Joko','Klaas']:
 mesh=bpy.data.objects[name].data;used=sorted(set(p.material_index for p in mesh.polygons));mats=list(mesh.materials);indices=[p.material_index for p in mesh.polygons];mesh.materials.clear()
 for i in used:mesh.materials.append(mats[i])
 mapping={old:new for new,old in enumerate(used)}
 for poly,index in zip(mesh.polygons,indices):poly.material_index=mapping[index]
for mat in list(bpy.data.materials):
 if mat.users==0:bpy.data.materials.remove(mat)
for im in list(bpy.data.images):
 if im.users==0:bpy.data.images.remove(im)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Joko-und-Klaas-Bond.blend'))
bpy.ops.wm.obj_export(filepath=str(root/'Joko-und-Klaas-Bond.obj'),export_selected_objects=True,export_materials=True,path_mode='COPY')
for name in ['Joko','Klaas']:
 obj=bpy.data.objects[name];points=[obj.matrix_world@v.co for v in obj.data.vertices];height=max(v.z for v in points)-min(v.z for v in points)
 print('CHECK',name,'vertices',len(obj.data.vertices),'triangles',sum(len(p.vertices)-2 for p in obj.data.polygons),'height',height)
 assert len(obj.data.vertices)==377 and len(obj.data.polygons)==712
 assert abs(height-obj['target_height_m'])<.00001
