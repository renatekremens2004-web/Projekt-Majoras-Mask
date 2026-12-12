import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from hat import geometry
root,output=map(Path,sys.argv[sys.argv.index('--')+1:])
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
f=geometry(root/'model/model.dae');vertices=[];faces=[];uv=[]
for face in f:
 faces.append(tuple(range(len(vertices),len(vertices)+3)))
 for p,n,t in face:vertices.append((float(p[0]),float(-p[2]),float(p[1])));uv.append(tuple(t))
mesh=bpy.data.meshes.new('supplied-hat');mesh.from_pydata(vertices,[],faces);obj=bpy.data.objects.new('supplied-hat',mesh);bpy.context.collection.objects.link(obj);layer=mesh.uv_layers.new()
for i,loop in enumerate(layer.data):loop.uv=uv[i]
mat=bpy.data.materials.new('original-albedo');mat.use_nodes=True;tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(root/'model/textures/lambert1_albedo.jpg'));bsdf=mat.node_tree.nodes.get('Principled BSDF');mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color']);bsdf.inputs['Roughness'].default_value=.8;obj.data.materials.append(mat)
bpy.ops.object.camera_add(location=(3,-5,3));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.05))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=3.6
bpy.ops.object.light_add(type='AREA',location=(-3,-4,6));bpy.context.object.data.energy=800;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=5
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=s.render.resolution_y=256;s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.filepath=str(output);s.world=bpy.data.worlds.new('World');s.world.color=(.35,.35,.35);s.view_settings.exposure=2
bpy.ops.object.light_add(type='AREA',location=(3,2,4));bpy.context.object.data.energy=1200;bpy.context.object.data.size=3
bpy.ops.render.render(write_still=True)
