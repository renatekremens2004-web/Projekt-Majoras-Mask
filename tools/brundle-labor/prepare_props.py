"""Import the supplied electric box and COMPLETE supplied computer model.
Only existing mesh vertices/material images are converted; no replacement model.
"""
import bpy,json,sys,math,zipfile,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(sys.argv[sys.argv.index('--')+1]);OUT.mkdir(exist_ok=True,parents=True)
SOURCE=ROOT/'assets/Brundle-Labor-Innenraum/Quellen'
TMP=OUT/'Originaldateien';TMP.mkdir(exist_ok=True)

def extract(archive,dest):
    dest.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(archive)as z:
        for info in z.infolist():
            path=Path(info.filename);assert not path.is_absolute()and '..'not in path.parts
            if not info.is_dir():
                target=dest/path;target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(z.read(info))

extract(SOURCE/'Elektrokasten/Original.zip',TMP/'Elektrokasten')
extract(SOURCE/'Terminal/Original.zip',TMP/'Terminal')
extract(TMP/'Terminal/source/model.zip',TMP/'Terminal')

def image(path,noncolor=False):
    im=bpy.data.images.load(str(path),check_existing=False)
    if max(im.size)>512:
        scale=512/max(im.size);im.scale(max(1,round(im.size[0]*scale)),max(1,round(im.size[1]*scale)))
    if noncolor:im.colorspace_settings.name='Non-Color'
    im.pack();return im

def import_supplied_dae(path):
    # This Blender build omits the Collada operator. Read the actual supplied
    # position/index/UV/normal streams and node matrices directly instead.
    doc=ET.parse(path).getroot();ns={'c':doc.tag.split('}')[0][1:]}
    geometries={g.attrib['id']:g for g in doc.findall('c:library_geometries/c:geometry',ns)}
    mats={m.attrib['id']:bpy.data.materials.new(m.attrib.get('name',m.attrib['id']))for m in doc.findall('c:library_materials/c:material',ns)}
    up=doc.findtext('c:asset/c:up_axis',namespaces=ns)
    conversion=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))if up=='Y_UP'else Matrix.Identity(4)
    def visit(node,parent):
        transform=Matrix.Identity(4)
        for item in node:
            kind=item.tag.split('}')[-1]
            if kind=='matrix':
                values=list(map(float,item.text.split()));transform=transform@Matrix([values[i:i+4]for i in range(0,16,4)])
            elif kind=='translate':transform=transform@Matrix.Translation(Vector(tuple(map(float,item.text.split()))))
            elif kind=='scale':transform=transform@Matrix.Diagonal((*map(float,item.text.split()),1))
            elif kind=='rotate':
                x,y,z,a=map(float,item.text.split());transform=transform@Matrix.Rotation(math.radians(a),4,Vector((x,y,z)))
        world=parent@transform
        for instance in node.findall('c:instance_geometry',ns):
            g=geometries[instance.attrib['url'][1:]];m=g.find('c:mesh',ns);sources={}
            for source in m.findall('c:source',ns):
                raw=list(map(float,source.find('c:float_array',ns).text.split()));accessor=source.find('c:technique_common/c:accessor',ns);stride=int(accessor.attrib.get('stride',1));sources[source.attrib['id']]=[raw[i:i+stride]for i in range(0,len(raw),stride)]
            vertex_sources={v.attrib['id']:v.find('c:input',ns).attrib['source'][1:]for v in m.findall('c:vertices',ns)}
            bindings={i.attrib['symbol']:i.attrib['target'][1:]for i in instance.findall('c:bind_material/c:technique_common/c:instance_material',ns)}
            points=[];polys=[];corner_uv=[];corner_normal=[];material_ids=[];material_names=[]
            for primitive in m:
                kind=primitive.tag.split('}')[-1]
                if kind not in ['polylist','triangles']:continue
                inputs={i.attrib['semantic']:(i.attrib['source'][1:],int(i.attrib.get('offset',0)))for i in primitive.findall('c:input',ns)}
                stride=max(off for _,off in inputs.values())+1;indices=list(map(int,primitive.find('c:p',ns).text.split()))
                counts=list(map(int,primitive.find('c:vcount',ns).text.split()))if kind=='polylist'else[3]*int(primitive.attrib['count'])
                mat_id=bindings[primitive.attrib['material']]
                if mat_id not in material_names:material_names.append(mat_id)
                cursor=0
                for count in counts:
                    ids=[];uvs=[];normals=[]
                    for j in range(count):
                        offset=cursor+j*stride;source,at=inputs['VERTEX'];p=sources[vertex_sources[source]][indices[offset+at]][:3]
                        ids.append(len(points));points.append(p)
                        source,at=inputs['TEXCOORD'];uvs.append(sources[source][indices[offset+at]][:2])
                        source,at=inputs['NORMAL'];normals.append(sources[source][indices[offset+at]][:3])
                    polys.append(ids);corner_uv.extend(uvs);corner_normal.extend(normals);material_ids.append(material_names.index(mat_id));cursor+=count*stride
            mesh=bpy.data.meshes.new(g.attrib['id']);mesh.from_pydata(points,[],polys);mesh.update()
            for name in material_names:mesh.materials.append(mats[name])
            uv=mesh.uv_layers.new(name='Supplied Collada UVs')
            for poly,mat_idx in zip(mesh.polygons,material_ids):poly.material_index=mat_idx;poly.use_smooth=True
            for loop,co in zip(uv.data,corner_uv):loop.uv=co
            mesh.normals_split_custom_set(corner_normal)
            obj=bpy.data.objects.new(g.attrib['id'],mesh);bpy.context.scene.collection.objects.link(obj);obj.matrix_world=conversion@world
        for child in node.findall('c:node',ns):visit(child,world)
    visual=doc.find('c:library_visual_scenes/c:visual_scene',ns)
    for node in visual.findall('c:node',ns):visit(node,Matrix.Identity(4))

for tag in ['Elektrokasten','Terminal']:
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    if tag=='Elektrokasten':
        path=next((TMP/tag).rglob('*.obj'));bpy.ops.wm.obj_import(filepath=str(path))
    else:
        path=TMP/'Terminal/model/model.dae';import_supplied_dae(path)
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert objects
    for obj in objects:
        obj['source_archive_sha256']=hashlib.sha256((SOURCE/tag/'Original.zip').read_bytes()).hexdigest()
        for slot in obj.material_slots:
            if not slot.material:continue
            mat=slot.material;mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear();links=mat.node_tree.links
            bs=nodes.new('ShaderNodeBsdfPrincipled');out=nodes.new('ShaderNodeOutputMaterial');links.new(bs.outputs['BSDF'],out.inputs['Surface'])
            if tag=='Elektrokasten':
                folder=path.parent;prefix='pneumo_machine_electricBox';albedo=folder/(prefix+'_diffuse.png');normal=folder/(prefix+'_normalmap.png');roughness=None;metallic=None;emission=None
                bs.inputs['Roughness'].default_value=.65
            else:
                prefix='ComputerBody'if 'ComputerBody'in mat.name else'Details';folder=path.parent/'textures';albedo=folder/(prefix+'_albedo.jpg');normal=folder/(prefix+'_normal.png');roughness=folder/(prefix+'_roughness.jpg');metallic=folder/(prefix+'_metallic.jpg');emission=folder/(prefix+'_emissive.jpg')
            tex=nodes.new('ShaderNodeTexImage');tex.image=image(albedo);links.new(tex.outputs['Color'],bs.inputs['Base Color'])
            if normal.exists():
                tex=nodes.new('ShaderNodeTexImage');tex.image=image(normal,True);n=nodes.new('ShaderNodeNormalMap');links.new(tex.outputs['Color'],n.inputs['Color']);links.new(n.outputs['Normal'],bs.inputs['Normal'])
            for file,input_name in [(roughness,'Roughness'),(metallic,'Metallic'),(emission,'Emission Color')]:
                if file is not None and file.exists():
                    tex=nodes.new('ShaderNodeTexImage');tex.image=image(file,input_name!='Emission Color');links.new(tex.outputs['Color'],bs.inputs[input_name])
                    if input_name=='Emission Color':bs.inputs['Emission Strength'].default_value=.65
    points=[o.matrix_world@Vector(v)for o in objects for v in o.bound_box]
    lo=Vector(tuple(min(v[k]for v in points)for k in range(3)));hi=Vector(tuple(max(v[k]for v in points)for k in range(3)))
    triangles=sum(len(o.data.loop_triangles)for o in objects)
    for obj in objects:obj.data.calc_loop_triangles()
    triangles=sum(len(o.data.loop_triangles)for o in objects)
    # Bake only the imported world transform and translate its original bottom
    # to the origin. This keeps complete multi-mesh models together on import.
    center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    for obj in objects:
        matrix=obj.matrix_world.copy()
        obj.data=obj.data.copy()
        obj.data.transform(Matrix.Translation(-center)@matrix)
        obj.parent=None;obj.matrix_world=Matrix.Identity(4);obj.name=tag+' — '+obj.name
    metadata={'source_file':path.name,'source_archive_sha256':hashlib.sha256((SOURCE/tag/'Original.zip').read_bytes()).hexdigest(),'objects':[o.name for o in objects],'source_bounds':[list(lo),list(hi)],'normalized_dimensions':list(hi-lo),'triangles':triangles,'mesh_replaced':False,'packed_image_dimensions':{n.image.name:list(n.image.size)for obj in objects for mat in obj.data.materials if mat and mat.use_nodes for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'and n.image}}
    (OUT/(tag+'.json')).write_text(json.dumps(metadata,indent=2)+'\n')
    # Save the clean editable imported asset before adding preview helpers.
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(tag+'.blend')),compress=True)
    scene=bpy.context.scene;world=bpy.data.worlds.new('Neutrale Quellmodellvorschau');world.use_nodes=True;scene.world=world;world.node_tree.nodes['Background'].inputs[0].default_value=(.09,.10,.12,1);world.node_tree.nodes['Background'].inputs[1].default_value=.7
    width=max(hi.x-lo.x,hi.y-lo.y);height=hi.z-lo.z;span=max(width,height);target=Vector((0,0,height*.45))
    for loc,power in [((-span,-span,span*1.5),300*span*span),((span,span,span),150*span*span)]:
        bpy.ops.object.light_add(type='AREA',location=loc);lamp=bpy.context.object;lamp.data.energy=power;lamp.data.size=span;lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(span*1.8,-span*3,span*1.7));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span*1.7;scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=4;scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.render.filepath=str(OUT/(tag+'.png'));bpy.ops.render.render(write_still=True)
    print('SUPPLIED_PROP_READY',tag,json.dumps(metadata),flush=True)
