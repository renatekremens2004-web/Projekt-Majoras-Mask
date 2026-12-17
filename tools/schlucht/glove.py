"""Blender import step for a local copy of Master Hand.fbx. Export bind data only."""
import bpy
import sys
import json

src,dest=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
# The file also has a detached 13-vertex prop with no skin or parent.
obj,=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.find_armature()]
arm=obj.find_armature()
bones=arm.data.bones
joints=[{'name':b.name,'parent':bones.find(b.parent.name) if b.parent else -1,
         'center':list(arm.matrix_world@b.head_local)} for b in bones]
assert len(joints)==22
vertices=[]
for v in obj.data.vertices:
    weights=[(bones.find(obj.vertex_groups[g.group].name),g.weight) for g in v.groups if g.weight>0]
    assert weights and min(j for j,w in weights)>=0
    pos=list(obj.matrix_world@v.co)
    vertices.append(dict(pos=pos,weights=weights))
faces=[list(t.vertices) for t in obj.data.loop_triangles]
assert len(vertices)==241 and len(faces)==474
with open(dest,'w') as f:
    json.dump(dict(vertices=vertices,joints=joints,faces=faces),f)
