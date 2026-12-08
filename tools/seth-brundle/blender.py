"""Build an editable photo-textured character using the supplied GE mesh and motions.
Run with Blender --background --python this-file -- MODEL_DIRECTORY PREVIEW_DIRECTORY.
"""
import bpy
import json
import math
from pathlib import Path
import struct
import sys
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--')+1:]
root, preview = map(Path, args[:2])
preview.mkdir(parents=True, exist_ok=True)
mesh_data = json.loads((root/'mesh.json').read_text())
binding = json.loads((root/'bind.json').read_text())
weights = json.loads((root/'vertex-joints.json').read_text())
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

B = Matrix(((1,0,0,.047),(0,0,-1,-.12),(0,1,0,.004316),(0,0,0,1)))
positions = [tuple(B@Vector((*v,1)))[:3] for v in mesh_data['vertices']]
mesh = bpy.data.meshes.new('Bond-Koerper-und-verfeinerter-Brundle-Kopf')
mesh.from_pydata(positions, [], [f['vertices'] for f in mesh_data['faces']])
mesh.update()
obj = bpy.data.objects.new('Seth Brundle — Fotokopf, grauer Smoking', mesh)
bpy.context.collection.objects.link(obj)
obj['source'] = 'User-supplied GoldenEye tuxedo OBJ, adapted original head; supplied Brundle photograph'
obj['rom_integrated'] = False
obj['generated_replacement_assets'] = False
obj['triangles'] = len(mesh.polygons)
names = list(dict.fromkeys(f['material'] for f in mesh_data['faces']))
for name in names:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = 1
    bs.inputs['Specular IOR Level'].default_value = 0
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(root/mesh_data['materials'][name]), check_existing=True)
    tex.image.pack()
    tex.interpolation = 'Linear' if name.startswith('Brundle') else 'Closest'
    tex.extension = 'REPEAT' if name == 'Brundle-Atlas' else 'EXTEND'
    mat.node_tree.links.new(tex.outputs['Color'], bs.inputs['Base Color'])
    mesh.materials.append(mat)
uv = mesh.uv_layers.new(name='Original-Koerper-und-Brundle-Foto-UV')
for poly, face in zip(mesh.polygons,mesh_data['faces']):
    poly.material_index = names.index(face['material'])
    for loop, co in zip(poly.loop_indices, face['uv']):
        uv.data[loop].uv = co
    poly.use_smooth = face['material'].startswith('Brundle')

# Real original joint positions, hierarchical deformation bones and seam helpers.
arm = bpy.data.armatures.new('GoldenEye-Originalskelett')
rig = bpy.data.objects.new('GoldenEye-Rig', arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
joint_matrix = {n['joint']:n['matrices'][0] for n in binding['nodes']}
labels = {5:'Becken',1:'Brust',0:'Kopf',2:'Oberarm.R',3:'Oberarm.L',14:'Unterarm.R',17:'Unterarm.L',15:'Hand.R',18:'Hand.L',10:'Oberschenkel.R',6:'Oberschenkel.L',11:'Unterschenkel.R',7:'Unterschenkel.L',12:'Fuss.R',8:'Fuss.L'}
bone_names = {}
parents = {}
for n in binding['nodes']:
    main = n['matrices'][0]
    parent = joint_matrix.get(n['parent_joint'])
    for idx in n['matrices']:
        if idx < 0:
            continue
        name = f'{idx:02d}_{labels.get(idx,"Nahthelfer")}'
        bone_names[idx] = name
        bone = arm.edit_bones.new(name)
        origin = B@Vector((*[binding['base'][str(idx)][k][3] for k in range(3)],1))
        bone.head = origin[:3]
        bone.tail = Vector(origin[:3])+Vector((0,0,.09))
        parents[idx] = parent
for idx, parent in parents.items():
    if parent is not None:
        arm.edit_bones[bone_names[idx]].parent = arm.edit_bones[bone_names[parent]]
bpy.ops.object.mode_set(mode='OBJECT')
arm.display_type = 'STICK'
rig.show_in_front = True
for idx, name in bone_names.items():
    ids = [i for i,w in enumerate(weights) if w == idx]
    group = obj.vertex_groups.new(name=name)
    if ids:
        group.add(ids,1,'REPLACE')
mod = obj.modifiers.new('Originales GoldenEye-Rig','ARMATURE')
mod.object = rig
obj.parent = rig
rig['motion_source'] = 'Original uploaded GoldenEye USA idle and walk, decoded from the ROM; seam matrices preserved'

factor = 65/1.848764*16
S = Matrix(((factor,0,0,.04*factor),(0,factor,0,.004316*factor),(0,0,factor,.12*factor),(0,0,0,1)))
raw = (root/'rig-matrices.bin').read_bytes()
def delta(frame, idx):
    nums = struct.unpack_from('>16h16H',raw,(frame*21+idx)*64)
    values = [(nums[i]*65536+nums[i+16])/65536 for i in range(16)]
    n64 = Matrix([values[i:i+4] for i in range(0,16,4)]).transposed()
    return B@S.inverted()@n64@S@B.inverted()
rest = {idx:arm.bones[name].matrix_local.copy() for idx,name in bone_names.items()}
actions = {}
rig.animation_data_create()
for label, start, count in [('GoldenEye — ruhig stehen',0,48),('GoldenEye — laufen',48,24)]:
    action = bpy.data.actions.new(label)
    action.use_fake_user = True
    rig.animation_data.action = action
    actions[label] = action
    previous_quat = {}
    for f in range(count):
        world = {idx:delta(start+f,idx)@rest[idx] for idx in bone_names}
        for idx,name in bone_names.items():
            parent = parents[idx]
            if parent is None:
                basis = rest[idx].inverted()@world[idx]
            else:
                local_rest = rest[parent].inverted()@rest[idx]
                basis = local_rest.inverted()@world[parent].inverted()@world[idx]
            pb = rig.pose.bones[name]
            pb.rotation_mode = 'QUATERNION'
            loc, quat, scale = basis.decompose()
            if idx in previous_quat and quat.dot(previous_quat[idx]) < 0:
                quat.negate()
            previous_quat[idx] = quat.copy()
            pb.location, pb.rotation_quaternion, pb.scale = loc,quat,scale
            for path in ('location','rotation_quaternion','scale'):
                pb.keyframe_insert(data_path=path,frame=f+1,group=name)
    for fc in action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')

scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start,scene.frame_end = 1,48
rig.animation_data.action = actions['GoldenEye — ruhig stehen']
scene.frame_set(1)
# Verify the actual Blender deformation against the source matrix poses.
errors = []
for label, start, checks in [('GoldenEye — ruhig stehen',0,[1,24,48]),('GoldenEye — laufen',48,[1,12,24])]:
    rig.animation_data.action = actions[label]
    for f in checks:
        scene.frame_set(f)
        bpy.context.view_layer.update()
        evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        em = evaluated.to_mesh()
        worst = 0
        for i,v in enumerate(em.vertices):
            expected = delta(start+f-1,weights[i])@Vector((*positions[i],1))
            worst = max(worst,(v.co-Vector(expected[:3])).length)
        evaluated.to_mesh_clear()
        errors.append({'action':label,'frame':f,'max_vertex_error_m':worst})
assert max(e['max_vertex_error_m'] for e in errors)<.00025, errors
(root/'rig-verification.json').write_text(json.dumps(errors,indent=2)+'\n')
rig.animation_data.action = actions['GoldenEye — ruhig stehen']
scene.frame_set(1)

world = bpy.data.worlds.new('Neutrale Modellvorschau')
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.075,.085,.10,1)
world.node_tree.nodes['Background'].inputs[1].default_value = .6
for loc,energy,size in [((-3,-4,4),400,4),((3,-2,2),220,3),((0,3,3),250,3)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light = bpy.context.object
    light.name = 'Vorschaulicht'
    light.data.energy,light.data.size = energy,size
    light.rotation_euler = (Vector((0,0,1.2))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = 'Modellvorschau — keine Spielkamera'
cam.data.type = 'ORTHO'
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = False
scene.render.threads_mode = 'FIXED'
scene.render.threads = 4
scene.render.resolution_x,scene.render.resolution_y = 1200,1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'
def shot(name,pos,at,scale):
    cam.location = pos
    cam.rotation_euler = (Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = scale
    scene.render.filepath = str(preview/(name+'.png'))
    bpy.ops.render.render(write_still=True)
shot('Front',(0,-6,1.15),(0,0,.94),2.08)
shot('Kopf',(.15,-4,1.85),(0,0,1.72),.43)
shot('Kopf-Dreiviertel',(1.7,-4,1.85),(0,0,1.72),.43)
shot('Kopf-Seite',(4,-.08,1.78),(0,0,1.72),.43)
shot('Dreiviertel',(3,-6,1.4),(0,0,.94),2.08)
shot('Seite',(5,-.4,1.4),(0,0,.94),2.08)
cam.location = (0,-6,1.15)
cam.rotation_euler = (Vector((0,0,.94))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale = 2.08
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.wm.obj_export(filepath=str(root/'Seth-Brundle.obj'),export_selected_objects=True,export_materials=True,path_mode='COPY',apply_modifiers=False)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_distance = 3.2
        area.spaces.active.region_3d.view_location = (0,0,1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Seth-Brundle.blend'))
print('BRUNDLE_BUILD_COMPLETE',json.dumps({'triangles':len(mesh.polygons),'bones':len(arm.bones),'max_rig_error_m':max(e['max_vertex_error_m'] for e in errors)}))
