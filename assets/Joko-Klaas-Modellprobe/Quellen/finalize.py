import bpy
from mathutils import Vector
from pathlib import Path
root=Path('/tmp/bond-study/variants');bpy.ops.wm.open_mainfile(filepath=str(root/'Joko-und-Klaas-Bond.blend'));s=bpy.context.scene
for name in ['Joko','Klaas']:
 for poly in bpy.data.objects[name].data.polygons:
  if poly.material_index>=25:poly.use_smooth=True
cam=s.camera
# Save the actual mesh/material result, then render the comparison and details.
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Joko-und-Klaas-Bond.blend'))
bpy.ops.wm.obj_export(filepath=str(root/'Joko-und-Klaas-Bond.obj'),export_selected_objects=True,export_materials=True,path_mode='COPY')
def shot(name,pos,at,scale,w=1400,h=1000):
 cam.location=pos;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(root/(name+'.png'));bpy.ops.render.render(write_still=True)
shot('Front',(0,-6,1.25),(0,0,1.0),2.75)
shot('Dreiviertel',(3,-6,2.1),(0,0,1.0),2.75)
for name in ['Joko','Klaas']:
 obj=bpy.data.objects[name];center=obj.matrix_world@Vector((-.045,.115,1.739));shot(name+'-Kopf',center+Vector((0,-3,.03)),center,.34,700,700)
