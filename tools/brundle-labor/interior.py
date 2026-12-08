"""Assemble Brundle's lab exclusively from existing supplied model/game assets.

Blender --background --python tools/brundle-labor/interior.py -- OUTPUT_DIRECTORY
No primitives, generated artwork, replacement pods or new furniture are used.
"""
import bpy,json,math,sys,hashlib
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(sys.argv[sys.argv.index('--')+1]);OUT.mkdir(parents=True,exist_ok=True)
ASSETS=ROOT/'assets'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.fps=24
scene.frame_start,scene.frame_end=1,60

def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
room_collection=collection('01 — Vorhandene Raumteile')
seth_collection=collection('02 — Seth Brundle, vorhandenes Rig')
pods_collection=collection('03 — Zwei Original-Telepods, gemeinsame Meshdaten')
preview_collection=collection('04 — Vorschaukamera und Licht')
furniture_collection=collection('05 — Originalmoebel und gelieferte Konsolen')

def link(obj,c):
    for existing in list(obj.users_collection):existing.objects.unlink(obj)
    c.objects.link(obj)

def append_objects(path,names,c):
    requested=list(names)
    with bpy.data.libraries.load(str(path),link=False)as(src,dst):dst.objects=list(requested)
    result={name:o for name,o in zip(requested,dst.objects)}
    for obj in result.values():link(obj,c)
    return result

house_path=ASSETS/'Brundle-Labor-Haus/Modell/Brundle-Labor-Haus.blend'
house_json=json.loads((ASSETS/'Brundle-Labor-Haus/Modell/houses.json').read_text())[0]
loaded=append_objects(house_path,['Kakariko-Haus-Original','Original-Holztuer-1'],room_collection)
source=loaded['Kakariko-Haus-Original'];entry=loaded['Original-Holztuer-1']
root=bpy.data.objects.new('Raum — Originalhaus um 90 Grad gedreht',None);room_collection.objects.link(root);root.rotation_euler.z=-math.pi/2
root['source']='Existing extracted Kakariko house; unchanged positions, reoriented for lab entrance'

def subset(name,indices):
    verts=[tuple(v.co)for v in source.data.vertices]
    polys=[source.data.polygons[i]for i in indices]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],[list(reversed(p.vertices))for p in polys]);mesh.update()
    for mat in source.data.materials:mesh.materials.append(mat)
    uv=mesh.uv_layers.new(name='Originale UVs, Innenseite')
    for poly,orig in zip(mesh.polygons,polys):
        poly.material_index=orig.material_index
        for li,old_li in zip(poly.loop_indices,reversed(orig.loop_indices)):uv.data[li].uv=source.data.uv_layers.active.data[old_li].uv
    obj=bpy.data.objects.new(name,mesh);room_collection.objects.link(obj);obj.parent=root
    obj['source']='Subset of supplied Kakariko exterior mesh; original points; winding reversed'
    return obj
roof_indices=[i for i,f in enumerate(house_json['faces'])if f.get('source_group')==9]
walls=subset('Innenwaende — vorhandene Kakariko-Hauswaende',[i for i in range(len(house_json['faces']))if i not in roof_indices])
ceiling=subset('Decke — Unterseite des vorhandenen Dachs',roof_indices)
entry.parent=root;entry.rotation_euler.z=math.pi/2
entry.name='Eingangstuer — originales Holzmodell, geoeffnet'
bpy.data.objects.remove(source,do_unlink=True)

# Floor: the actual original twelve triangles, stretched to the house footprint.
floor_root=ASSETS/'Brundle-Labor-Innenraum/Quellen/Boden'
floor_source=json.loads((floor_root/'floor.json').read_text())
verts=[];faces=[];uvs=[];lookup={}
for face in floor_source['faces']:
    tri=[]
    for vertex in face['vertices']:
        x,y,z=vertex['position'];key=(x,y,z)
        if key not in lookup:lookup[key]=len(verts);verts.append((x*8/264,-(z-96)*8/288,0))
        tri.append(lookup[key])
    faces.append(tri);uvs.append([v['uv']for v in face['vertices']])
mesh=bpy.data.meshes.new('Originaler MM-Fliesenboden');mesh.from_pydata(verts,[],faces);mesh.update()
floor=bpy.data.objects.new('Boden — originaler MM-Fliesenboden',mesh);room_collection.objects.link(floor)
floor['source']=floor_source['source'];floor['adaptation']='Original floor points stretched to 8 x 8 metres; no new faces'
material=bpy.data.materials.new('Originale MM-Bodenfliesen');material.use_nodes=True
nodes=material.node_tree.nodes;links=material.node_tree.links;bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0
meta=next(iter(floor_source['materials'].values()))
tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(floor_root/meta['texture']),check_existing=True);tex.image.pack();tex.interpolation='Linear';tex.extension='REPEAT'
coords=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');comb=nodes.new('ShaderNodeCombineXYZ');links.new(coords.outputs['UV'],sep.inputs[0])
for axis,flags in [('X',meta['cms']),('Y',meta['cmt'])]:
    value=sep.outputs[axis]
    if flags&1:
        mirror=nodes.new('ShaderNodeMath');mirror.operation='PINGPONG';mirror.inputs[1].default_value=1;links.new(value,mirror.inputs[0]);value=mirror.outputs[0]
    links.new(value,comb.inputs[axis])
links.new(comb.outputs[0],tex.inputs['Vector'])
tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=meta['tint'];links.new(tex.outputs['Color'],tint.inputs[1]);links.new(tint.outputs[0],bs.inputs['Base Color'])
mesh.materials.append(material);uv=mesh.uv_layers.new(name='Originale MM-Boden-UVs')
for poly,coords in zip(mesh.polygons,uvs):
    for li,co in zip(poly.loop_indices,coords):uv.data[li].uv=co

# Reuse the wood pixels already present on the original wooden door for the
# inner roof. UV selection avoids copying door handles/frames onto the ceiling.
wood=bpy.data.materials.new('Deckenholz — Ausschnitt der vorhandenen Tuertextur');wood.use_nodes=True
nodes=wood.node_tree.nodes;links=wood.node_tree.links;bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0
tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ASSETS/'Brundle-Labor-Haus/Modell/tex_05004F50_7b4dfd05aa.png'),check_existing=True);tex.image.pack();tex.interpolation='Linear'
uvnode=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');comb=nodes.new('ShaderNodeCombineXYZ');links.new(uvnode.outputs['UV'],sep.inputs[0])
for axis,span,offset in [('X',14/64,16/64),('Y',29/128,1-57/128)]:
    fract=nodes.new('ShaderNodeMath');fract.operation='FRACT';links.new(sep.outputs[axis],fract.inputs[0])
    mul=nodes.new('ShaderNodeMath');mul.operation='MULTIPLY_ADD';mul.inputs[1].default_value=span;mul.inputs[2].default_value=offset;links.new(fract.outputs[0],mul.inputs[0]);links.new(mul.outputs[0],comb.inputs[axis])
links.new(comb.outputs[0],tex.inputs['Vector'])
tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(235/255,200/255,145/255,1);links.new(tex.outputs['Color'],tint.inputs[1]);links.new(tint.outputs[0],bs.inputs['Base Color'])
ceiling.data.materials.clear();ceiling.data.materials.append(wood)
for poly in ceiling.data.polygons:poly.material_index=0

# Append Seth's real existing model, original actions, and the original rig.
seth_path=ASSETS/'Seth-Brundle/Modell/Seth-Brundle.blend'
with bpy.data.libraries.load(str(seth_path),link=False)as(src,dst):
    dst.objects=[n for n in src.objects if n=='GoldenEye-Rig' or n.startswith('Seth Brundle')]
seth_objects=dst.objects
for obj in seth_objects:link(obj,seth_collection)
rig=next(o for o in seth_objects if o.type=='ARMATURE');seth=next(o for o in seth_objects if o.type=='MESH')
rig.location=(-1.9,-1.6,0);rig.rotation_euler.z=-.12
rig.animation_data.action=next(a for a in bpy.data.actions if a.name.startswith('GoldenEye — ruhig stehen'))
rig.name='Seth Brundle — originales GoldenEye-Rig'

# Use the existing visibility-reduced native export of the ORIGINAL Telepod.
# Its seven part meshes are shared by A/B; its original 49 sampled mechanical
# poses are converted back to Blender coordinates without inventing motion.
pod_path=ASSETS/'Telepod/pod.json';pod=json.loads(pod_path.read_text())
mat_names=list(dict.fromkeys(m for m,t in pod['triangles']))
with bpy.data.libraries.load(str(ASSETS/'Telepod/telepod-original-n64.blend'),link=False)as(src,dst):dst.materials=list(mat_names)
pod_materials=dict(zip(mat_names,dst.materials))
factor=80/5.9503378868*16
B=Matrix(((factor,0,0,0),(0,0,factor,0),(0,-factor,0,0),(0,0,0,1)));inv=B.inverted()
part_meshes={};part_arrays={};source_height=5.817908470118921
height=2.75;scale=height/source_height
for part in range(7):
    triangles=[(mat,tri)for mat,tri in pod['triangles']if tri[0][8]==part]
    points=[];index={};polys=[];normals=[]
    for mat,tri in triangles:
        ids=[]
        for v in tri:
            key=tuple(v[2:5])
            if key not in index:index[key]=len(points);points.append(tuple(inv@Vector((*key,1)))[:3])
            ids.append(index[key]);normals.append(Vector((v[5],-v[7],v[6])).normalized())
        polys.append(ids)
    me=bpy.data.meshes.new('Original-Telepod-Teil-'+str(part));me.from_pydata(points,[],polys);me.update()
    names=list(dict.fromkeys(mat for mat,tri in triangles))
    for name in names:me.materials.append(pod_materials[name])
    for poly,(mat,tri)in zip(me.polygons,triangles):poly.material_index=names.index(mat);poly.use_smooth=True
    me.normals_split_custom_set(normals)
    part_meshes[part]=me;part_arrays[part]=np.c_[np.array(points),np.ones(len(points))]

pod_instances=[]
for label,position in [('A',(-1.45,1.45,0)),('B',(2.35,1.45,0))]:
    controller=bpy.data.objects.new('Telepod '+label+' — Originalmechanik',None);pods_collection.objects.link(controller);controller.location=position;controller.scale=(scale,)*3
    controller['source']='Existing adapted original telepod6.blend via existing pod.json; linked meshes'
    controller['height_m']=height;controller['closed_frame']=1;controller['open_frame']=60
    parts=[]
    for part in range(7):
        obj=bpy.data.objects.new('Telepod '+label+' — Teil '+str(part),part_meshes[part]);pods_collection.objects.link(obj);obj.parent=controller;obj.rotation_mode='QUATERNION'
        obj.animation_data_create();action=bpy.data.actions.new('Originalbewegung '+label+' Teil '+str(part));obj.animation_data.action=action
        previous=None
        for i,pose in enumerate(pod['poses']):
            matrix=inv@Matrix(pose[part])@B;loc,quat,scl=matrix.decompose()
            if previous is not None and quat.dot(previous)<0:quat.negate()
            previous=quat.copy();obj.location=loc;obj.rotation_quaternion=quat;obj.scale=scl
            frame=round(1+59*i/48)
            for path in ('location','rotation_quaternion','scale'):obj.keyframe_insert(data_path=path,frame=frame,group='Originalmechanik')
        for fc in action.fcurves:
            for key in fc.keyframe_points:key.interpolation='LINEAR'
        parts.append(obj)
    pod_instances.append((controller,parts))

# Original inn furniture: no chairs, flowers or room fragments are attached.
furniture_root=ASSETS/'Brundle-Labor-Innenraum/Quellen/Moebel'
furniture_source=json.loads((furniture_root/'furniture.json').read_text())
static_objects=[]
def furniture_material(name,meta):
    mat=bpy.data.materials.get(name)
    if mat:return mat
    mat=bpy.data.materials.new(name);mat.use_nodes=True;nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0
    tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(furniture_root/meta['texture']),check_existing=True);tex.image.pack();tex.interpolation='Linear';tex.extension='REPEAT'
    uv=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');comb=nodes.new('ShaderNodeCombineXYZ');links.new(uv.outputs['UV'],sep.inputs[0])
    for axis,flags in [('X',meta['cms']),('Y',meta['cmt'])]:
        value=sep.outputs[axis]
        if flags&2:
            clamp=nodes.new('ShaderNodeClamp');links.new(value,clamp.inputs[0]);value=clamp.outputs[0]
        elif flags&1:
            mirror=nodes.new('ShaderNodeMath');mirror.operation='PINGPONG';mirror.inputs[1].default_value=1;links.new(value,mirror.inputs[0]);value=mirror.outputs[0]
        links.new(value,comb.inputs[axis])
    links.new(comb.outputs[0],tex.inputs['Vector']);tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=meta['tint'];links.new(tex.outputs['Color'],tint.inputs[1]);links.new(tint.outputs[0],bs.inputs['Base Color'])
    return mat
def furniture_mesh(tag,name,size,position,yaw=0):
    item=furniture_source['items'][tag];lo,hi=map(np.array,item['bounds']);dims=hi-lo;center=np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]);points=[];polys=[];index={}
    for face in item['faces']:
        tri=[]
        for vertex in face['vertices']:
            v=np.array(vertex['position'])-center;key=tuple(vertex['position'])
            if key not in index:index[key]=len(points);points.append((v[0]*size[0]/dims[0],-v[2]*size[1]/dims[2],v[1]*size[2]/dims[1]))
            tri.append(index[key])
        polys.append(tri)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(points,[],polys);mesh.update();names=list(dict.fromkeys(f['material']for f in item['faces']))
    for n in names:mesh.materials.append(furniture_material(n,item['materials'][n]))
    uv=mesh.uv_layers.new(name='Originale Gasthof-UVs')
    for poly,face in zip(mesh.polygons,item['faces']):
        poly.material_index=names.index(face['material'])
        for li,vertex in zip(poly.loop_indices,face['vertices']):uv.data[li].uv=vertex['uv']
    obj=bpy.data.objects.new(name,mesh);furniture_collection.objects.link(obj);obj.location=position;obj.rotation_euler.z=yaw;obj['source']='Original Stock Pot Inn, room 3, source geometry/UVs preserved with documented scale';static_objects.append(obj);return obj
bed_scale=2.05/112
bed=furniture_mesh('Bett','Bett — Originalmodell aus dem Gasthof',(72*bed_scale,2.05,36*bed_scale),(3.1,-2.7,0))
table_a=furniture_mesh('Tisch','Arbeitstisch A — Originalmodell aus dem Gasthof',(.70,1.25,.80),(-.65,-3.45,0),math.pi/2)
table_b=bpy.data.objects.new('Arbeitstisch B — verknuepftes Originalmodell',table_a.data);furniture_collection.objects.link(table_b);table_b.location=(1.0,-3.45,0);table_b.rotation_euler.z=math.pi/2;static_objects.append(table_b)

def append_component(tag,height,position,yaw):
    directory=ASSETS/'Brundle-Labor-Innenraum/Bauteile';meta=json.loads((directory/(tag+'.json')).read_text());loaded=append_objects(directory/(tag+'.blend'),meta['objects'],furniture_collection)
    controller=bpy.data.objects.new(tag+' — vollstaendiges geliefertes Modell',None);furniture_collection.objects.link(controller);controller.location=position;controller.rotation_euler.z=yaw;controller.scale=(height/meta['normalized_dimensions'][2],)*3
    controller['source_archive_sha256']=meta['source_archive_sha256'];controller['complete_source_model']=True
    objects=list(loaded.values())
    for obj in objects:obj.parent=controller;static_objects.append(obj)
    return controller,objects
terminal,terminal_meshes=append_component('Terminal',1.55,(-3.35,-2.25,0),math.pi/2)
electric,electric_meshes=append_component('Elektrokasten',1.55,(.35,3.4,0),math.pi)

bpy.context.view_layer.update()
def world_bounds(objects):
    points=np.array([tuple(obj.matrix_world@v.co)for obj in objects for v in obj.data.vertices]);return points.min(0),points.max(0)
static_bounds={obj.name:world_bounds([obj])for obj in [bed,table_a,table_b]}
static_bounds['Terminal (vollstaendig)']=world_bounds(terminal_meshes)
static_bounds['Elektrokasten (vollstaendig)']=world_bounds(electric_meshes)
for name,(lo,hi)in static_bounds.items():
    assert np.all(lo[:2]>=-4)and np.all(hi[:2]<=4),(name,'outside room',lo,hi)
    assert abs(lo[2])<.001,(name,'not on floor',lo)
    assert hi[2]<4,(name,'ceiling',hi)

# Geometry checks in every Blender frame, including interpolation between the
# original sampled poses. Conservative 3D envelopes prove swing clearance.
checks=[];capsule_envelopes=[[],[]];seth_envelopes=[]
for frame in range(1,61):
    scene.frame_set(frame);bpy.context.view_layer.update();bounds=[]
    for instance,(controller,parts)in enumerate(pod_instances):
        points=[]
        for part,obj in enumerate(parts):
            matrix=np.array(obj.matrix_world);points.append((part_arrays[part]@matrix.T)[:,:3])
        points=np.concatenate(points);lo,hi=points.min(0),points.max(0);bounds.append((lo,hi));capsule_envelopes[instance].append((lo,hi))
        assert lo[0]>-4 and hi[0]<4 and lo[1]>-4 and hi[1]<4,(frame,instance,lo,hi)
        assert abs(lo[2])<.001 and hi[2]<4,(frame,instance,lo,hi)
    a,b=bounds;gap=float(b[0][0]-a[1][0]);assert gap>.10,(frame,gap)
    deps=bpy.context.evaluated_depsgraph_get();ev=seth.evaluated_get(deps);em=ev.to_mesh();verts=np.array([tuple(ev.matrix_world@v.co)for v in em.vertices]);ev.to_mesh_clear();lo,hi=verts.min(0),verts.max(0);seth_envelopes.append((lo,hi));assert abs(lo[2])<.001
    for pod_lo,pod_hi in bounds:assert hi[1]<pod_lo[1],(frame,'Seth in door sweep')
    for name,(f_lo,f_hi)in static_bounds.items():
        for pod_lo,pod_hi in bounds:
            delta=np.maximum(np.maximum(f_lo-pod_hi,pod_lo-f_hi),0)
            assert np.linalg.norm(delta)>.08,(frame,name,'in capsule sweep')
        delta=np.maximum(np.maximum(f_lo-hi,lo-f_hi),0)
        assert np.linalg.norm(delta)>.08,(frame,name,'touching Seth')
    checks.append({'frame':frame,'pod_gap_x_m':gap,'wall_clearance_m':float(min(a[0][0]+4,4-b[1][0])),'pod_floor_error_m':float(max(abs(a[0][2]),abs(b[0][2]))),'seth_floor_error_m':float(abs(lo[2]))})
envelopes=[(np.min([b[0]for b in env],0),np.max([b[1]for b in env],0))for env in capsule_envelopes]
seth_envelope=(np.min([b[0]for b in seth_envelopes],0),np.max([b[1]for b in seth_envelopes],0))
radius=.30
walkways=[[(-2,-3.6),(-1.9,-2.55),(-.35,-2.4),(-.7,-1.15)],[(-2,-3.6),(-1.9,-2.55),(-.1,-2.4),(2.35,-1.2)]]
for path in walkways:
    for start,end in zip(path,path[1:]):
        for t in np.linspace(0,1,101):
            p=np.array(start)*(1-t)+np.array(end)*t
            assert np.all(p-radius>=-4) and np.all(p+radius<=4)
            for lo,hi in envelopes+[seth_envelope]+list(static_bounds.values()):
                delta=np.maximum(lo[:2]-p,0)+np.minimum(hi[:2]-p,0)
                assert np.linalg.norm(delta)>radius,('Walkway blocked',p,lo,hi)
visible_triangles=0
for obj in bpy.data.objects:
    if obj.type=='MESH':obj.data.calc_loop_triangles();visible_triangles+=len(obj.data.loop_triangles)
verification={'frames_checked':60,'minimum_pod_to_pod_x_gap_m':min(c['pod_gap_x_m']for c in checks),'minimum_pod_to_wall_x_gap_m':min(c['wall_clearance_m']for c in checks),'maximum_pod_floor_error_m':max(c['pod_floor_error_m']for c in checks),'maximum_seth_floor_error_m':max(c['seth_floor_error_m']for c in checks),'walkway_radius_m':radius,'walkways_verified':walkways,'pod_envelopes':[[lo.tolist(),hi.tolist()]for lo,hi in envelopes],'pod_mesh_data_shared':all(pod_instances[0][1][i].data==pod_instances[1][1][i].data for i in range(7)),'visible_triangles':visible_triangles,'furniture_bounds':{n:[lo.tolist(),hi.tolist()]for n,(lo,hi)in static_bounds.items()},'furniture_checked_against_all_door_frames':True}
(OUT/'clearance.json').write_text(json.dumps(verification,indent=2)+'\n')
print('LAB_CLEARANCE_OK',json.dumps(verification),flush=True)

world=bpy.data.worlds.new('Labor — Vorschauumgebung');world.use_nodes=True;scene.world=world;world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.12,.15,1);world.node_tree.nodes['Background'].inputs[1].default_value=.25
for name,pos,target,power,size,color in [
    ('Vorschaulicht Eingang',(-1.5,-2.4,3.7),(0,1.5,1.3),650,4,(1,.91,.80)),
    ('Vorschaulicht Labor',(0,1,4.2),(0,1.2,0),650,4,(.85,.94,1)),
    ('Vorschaulicht links',(-3,0,2.8),(-1.4,1.5,1.5),260,2,(1,.95,.89)),
    ('Vorschaulicht rechts',(3.6,-1,3),(2.2,1.4,1.4),260,2,(.80,.90,1))]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
    obj=bpy.data.objects.new(name,data);preview_collection.objects.link(obj);obj.location=pos;obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
camdata=bpy.data.cameras.new('Labor-Modellvorschau');cam=bpy.data.objects.new('Labor-Modellvorschau',camdata);preview_collection.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES' if '--cycles' in sys.argv else 'BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=16
scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.cycles.max_bounces=6;scene.cycles.transmission_bounces=4;scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
def eye_camera():
    camdata.type='PERSP';camdata.lens=16;camdata.sensor_width=36;camdata.clip_start=.08;cam.location=(-2.2,-3.85,1.60);cam.rotation_euler=(Vector((.25,1.15,.85))-cam.location).to_track_quat('-Z','Y').to_euler()
def render(label,frame):
    scene.frame_set(frame);bpy.context.view_layer.update();scene.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
eye_camera();scene.frame_set(1)
scene['prototype']='Editable lab layout from existing assets; not an emulator capture or native MM scene'
provenance={'sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()for p in [house_path,seth_path,pod_path,ASSETS/'Telepod/telepod-original-n64.blend',floor_root/'floor.json',furniture_root/'furniture.json',ASSETS/'Brundle-Labor-Innenraum/Bauteile/Terminal.blend',ASSETS/'Brundle-Labor-Innenraum/Bauteile/Elektrokasten.blend']},'room_adaptation':'Existing Kakariko walls/roof reversed; existing MM floor stretched; original door wood UV crop reused on ceiling','new_artwork':False,'new_model_primitives':False,'native_game_integration':False,'fly_corpse_added':False,'pod_instances':2,'pod_height_m':height,'source_pod_triangles':len(pod['triangles']),'pod_pose_samples':49,'shared_pod_part_meshes':7,'bed_count':1,'table_count':2,'complete_supplied_terminal':True,'complete_supplied_electric_box':True}
(OUT/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
bpy.ops.object.select_all(action='DESELECT');seth.select_set(True);bpy.context.view_layer.objects.active=seth
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Brundle-Labor-Innenraum.blend'),compress=True)
if '--assemble-only' in sys.argv:
    print('LAB_ASSEMBLED',flush=True)
    sys.exit(0)
eye_camera();render('Labor-Geschlossen',1);render('Labor-Offen',60)
camdata.type='PERSP';camdata.lens=17;cam.location=(-.8,0,1.70);cam.rotation_euler=(Vector((.6,-2.8,.85))-cam.location).to_track_quat('-Z','Y').to_euler();render('Labor-Arbeitsbereich',1)
entry.rotation_euler.z=0
camdata.lens=14;cam.location=(-2.2,-2.25,1.65);cam.rotation_euler=(Vector((-3.35,-2.25,.78))-cam.location).to_track_quat('-Z','Y').to_euler();render('Labor-Terminal',1)
entry.rotation_euler.z=math.pi/2
camdata.lens=16;cam.location=(.015,2.4,1.65);cam.rotation_euler=(Vector((.35,3.4,.85))-cam.location).to_track_quat('-Z','Y').to_euler();render('Labor-Elektrokasten',1)
ceiling.hide_render=True;camdata.type='ORTHO';camdata.ortho_scale=15;cam.location=(0,0,13);cam.rotation_euler=(0,0,0);cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();render('Labor-Von-Oben',60)
ceiling.hide_render=False;eye_camera();scene.frame_set(1)
for image in bpy.data.images:
    if image.source=='FILE'and not image.packed_file:image.pack()
bpy.ops.object.select_all(action='DESELECT');seth.select_set(True);bpy.context.view_layer.objects.active=seth
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Brundle-Labor-Innenraum.blend'),compress=True)
print('LAB_BUILD_COMPLETE',flush=True)
