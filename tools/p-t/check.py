"""Read back the stand-alone model files, dimensions and texture references."""
from pathlib import Path
import json
import struct
import bpy
root = Path(__file__).resolve().parents[2]
assets = root/'assets/P-T-Modellprobe'
stem = str(assets/'P-und-T')
target = {'P':1.08,'T':2.06}
bpy.ops.wm.open_mainfile(filepath=stem+'.blend')
for name,height in target.items():
    obj = bpy.data.objects[name]
    assert len(obj.data.vertices)==377 and len(obj.data.polygons)==712
    assert len(obj.vertex_groups)==20
    assert abs(obj.dimensions.z-height)<1e-5
    assert not obj.data.validate()
    assert obj.animation_data is None
    print(name, list(obj.dimensions))
    assert tuple(bpy.data.images[name+'-face.png'].size)==(64,64)
    assert sum(1 for m in obj.data.materials if m.name.endswith('-jacke'))==1
    assert min(v.co.z for v in obj.data.vertices)==0
for img in bpy.data.images:
    if img.type=='IMAGE' and img.source=='FILE':
        assert img.packed_file and img.packed_file.data==(assets/img.name).read_bytes(), img.name
assert not bpy.data.actions and not bpy.data.objects.get('Klaas')
with open(stem+'.glb','rb') as f:
    magic,version,length,n,j=struct.unpack('<4sIII4s',f.read(20))
    assert magic==b'glTF' and version==2 and length==Path(stem+'.glb').stat().st_size
    data=json.loads(f.read(n))
    assert 'animations' not in data and len(data['meshes'])==2
    assert all('bufferView' in img for img in data['images'])
    assert len(data['images'])==24
    for m in data['meshes']:
        assert sum(data['accessors'][p['indices']]['count'] for p in m['primitives'])==712*3
textures = [line.split()[1] for line in Path(stem+'.mtl').read_text().splitlines() if line.startswith('map_Kd ')]
assert len(textures)==24 and all((assets/name).is_file() for name in textures)
for kind in ['glb','obj']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if kind=='glb':
        bpy.ops.import_scene.gltf(filepath=stem+'.glb')
    else:
        bpy.ops.wm.obj_import(filepath=stem+'.obj')
    bpy.context.view_layer.update()
    assert len(bpy.context.scene.objects)==2
    for name,height in target.items():
        ob=bpy.data.objects[name]
        zs = [(ob.matrix_world @ v.co).z for v in ob.data.vertices]
        world_height = max(zs)-min(zs)
        print(kind,name,world_height,len(ob.data.polygons),list(ob.dimensions))
        assert len(ob.data.polygons)==712 and abs(world_height-height)<1e-5
        assert all(node.image and node.image.size[0]>0 for m in ob.data.materials
                   for node in m.node_tree.nodes if node.type=='TEX_IMAGE')
print('All model checks passed.')
