"""Import the original extracted Kakariko geometry; only preview lights are added."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector

params=sys.argv[sys.argv.index('--')+1:]
root,output=map(Path,params[:2]);wanted=int(params[2]) if len(params)>2 else None
output.mkdir(parents=True,exist_ok=True)
houses=json.loads((root/'houses.json').read_text())
SCALE=.02

for house in houses:
    group=house['group']
    if wanted is not None and group!=wanted:continue
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
    origin=house['origin'];objects=[]
    transform=lambda v:((v[0]-origin[0])*SCALE,-(v[2]-origin[2])*SCALE,(v[1]-origin[1])*SCALE)
    def material(name,meta):
        mat=bpy.data.materials.get(name)
        if mat:return mat
        mat=bpy.data.materials.new(name);mat.use_nodes=True
        nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0
        tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(root/meta['texture']),check_existing=True);tex.image.pack();tex.interpolation='Linear';tex.extension='REPEAT'
        uv=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');comb=nodes.new('ShaderNodeCombineXYZ');links.new(uv.outputs['UV'],sep.inputs[0])
        for axis,flags in [('X',meta['cms']),('Y',meta['cmt'])]:
            value=sep.outputs[axis]
            if flags&2:
                clamp=nodes.new('ShaderNodeClamp');links.new(value,clamp.inputs[0]);value=clamp.outputs[0]
            elif flags&1:
                mirror=nodes.new('ShaderNodeMath');mirror.operation='PINGPONG';mirror.inputs[1].default_value=1;links.new(value,mirror.inputs[0]);value=mirror.outputs[0]
            links.new(value,comb.inputs[axis])
        links.new(comb.outputs[0],tex.inputs['Vector'])
        tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=meta['tint'];links.new(tex.outputs['Color'],tint.inputs[1]);links.new(tint.outputs[0],bs.inputs['Base Color'])
        mat['source_segment_address']=hex(meta['source_address']);mat['source_palette']=hex(meta['palette']) if meta['palette'] else ''
        return mat
    def mesh(name,faces,materials):
        # Merge identical source positions for editing, retaining per-corner UVs.
        points=[];index={};polys=[]
        for f in faces:
            tri=[]
            for v in f['vertices']:
                key=tuple(v['position'])
                if key not in index:index[key]=len(points);points.append(transform(key))
                tri.append(index[key])
            polys.append(tri)
        me=bpy.data.meshes.new(name);me.from_pydata(points,[],polys);me.update()
        obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)
        mats=list(dict.fromkeys(f['material']for f in faces))
        for m in mats:me.materials.append(material(m,materials[m]))
        layer=me.uv_layers.new(name='Originale-N64-UV')
        for poly,f in zip(me.polygons,faces):
            poly.material_index=mats.index(f['material'])
            for li,v in zip(poly.loop_indices,f['vertices']):layer.data[li].uv=v['uv']
        obj['source']='Uploaded OoT Europe PAL 1.0; original display-list vertices and UVs'
        obj['native_world_origin']=origin;obj['meters_per_native_unit']=SCALE
        objects.append(obj);return obj
    building=mesh('Kakariko-Haus-Original',house['faces'],house['materials'])
    for i,door in enumerate(house['doors']):
        obj=mesh('Original-Holztuer-'+str(i+1),door['faces'],door['materials'])
        obj['native_transition_actor']=door['native_actor_record']
        obj['mount_shift_native']=door['mount_shift_native']
        obj['closed_pose']='Original source door mesh; closed pose; mounted flush to extracted wall'
        theta=door['yaw']*math.pi/32768
        hinge_native=[door['position'][0]-27*math.cos(theta),door['position'][1],door['position'][2]+27*math.sin(theta)]
        hinge=Vector(transform(hinge_native))
        for v in obj.data.vertices:v.co-=hinge
        obj.location=hinge;obj.parent=building
        obj['hinge_native']=hinge_native
    if house.get('collision'):
        points=[];polys=[]
        for face in house['collision']:
            polys.append(list(range(len(points),len(points)+3)))
            points.extend(transform(v)for v in face['vertices'])
        me=bpy.data.meshes.new('Originale-Hauskollision');me.from_pydata(points,[],polys);me.update()
        collision=bpy.data.objects.new('COLLISION-Original-aus-OoT',me);bpy.context.collection.objects.link(collision)
        collision.hide_render=True;collision.hide_set(True);collision.display_type='WIRE';collision['source']='Original collision polygons selected by the original house bounds; no generated collider'
    world=bpy.data.worlds.new('Neutrale-Modellvorschau');world.use_nodes=True;bpy.context.scene.world=world;world.node_tree.nodes['Background'].inputs[0].default_value=(.09,.105,.12,1);world.node_tree.nodes['Background'].inputs[1].default_value=.65
    for pos,power,size in [((-8,-10,13),1100,8),((8,3,9),700,7),((0,5,12),500,6)]:
        bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.size=size;o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene=bpy.context.scene;scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.render.resolution_x=1200;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
    lo,hi=house['bounds'];height=(hi[1]-lo[1])*SCALE;width=max(hi[0]-lo[0],hi[2]-lo[2])*SCALE
    yaw=(house['doors'][0]['yaw'] if house['doors']else 0)*math.pi/32768
    def shot(name,angle):
        cam.location=(math.sin(angle)*18,-math.cos(angle)*18,height*.9+4)
        target=Vector((0,0,height*.45));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=max(width*1.6,height*1.6)
        scene.render.filepath=str(output/(f'Haus-{group}-{name}.png'));bpy.ops.render.render(write_still=True)
    shot('Vorne',yaw+.6)
    if wanted is not None:shot('Hinten',yaw+math.pi+.55)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=building
    bpy.ops.wm.obj_export(filepath=str(output/f'Kakariko-Haus-{group}.obj'),export_selected_objects=True,export_materials=True,path_mode='COPY',apply_modifiers=False)
    if wanted is not None:bpy.ops.wm.save_as_mainfile(filepath=str(output/'Brundle-Labor-Haus.blend'))
    print('HOUSE_READY',group,len(house['faces']),flush=True)
