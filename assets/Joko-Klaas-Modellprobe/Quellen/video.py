import bpy,math
from mathutils import Vector
from pathlib import Path
root=Path('/tmp/bond-study/variants');frames=Path('/tmp/bond-study/frames');frames.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'Joko-und-Klaas-Bond.blend'));s=bpy.context.scene;s.cycles.samples=2;s.cycles.use_denoising=False;s.render.resolution_x=1280;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.threads_mode='FIXED';s.render.threads=4
# A simple flat studio floor avoids sampling noise in the empty background.
floor=bpy.data.objects['Preview floor'];mat=bpy.data.materials.new('Video floor');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.035,.04,.05,1);out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs[0]);floor.data.materials.clear();floor.data.materials.append(mat)
cam=s.camera
for f in range(96):
 phase=f/95;angle=.42*math.sin(phase*math.tau)
 zoom=max(0,min(1,(phase-.40)/.28));zoom=zoom*zoom*(3-2*zoom)
 target=Vector((0,.1,1.0+.64*zoom));cam.location=target+Vector((math.sin(angle)*6,-math.cos(angle)*6,.23));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=2.75-1.42*zoom
 s.render.filepath=str(frames/f'{f:04d}.png');bpy.ops.render.render(write_still=True)
