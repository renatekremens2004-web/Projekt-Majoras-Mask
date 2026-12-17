"""Run inside Blender: convert the supplied FBX glove into native vertex data."""
import bpy
import sys
import json
from mathutils import Vector
src,dest=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
faces=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    for tri in o.data.loop_triangles:
        face=[]
        for i in tri.vertices:
            v=o.data.vertices[i]
            p=o.matrix_world@v.co
            n=(o.matrix_world.to_3x3().inverted().transposed()@v.normal).normalized()
            # Cold top light, deep red bounce and shadow in the seams.
            top=max(0,n.dot(Vector((-.45,.75,.49))))
            rim=max(0,n.dot(Vector((.82,.20,-.52))))
            low=max(0,-n.y)
            rgb=(96+165*top+100*rim+107*low,88+167*top+52*rim,110+161*top+76*rim)
            face.append([round(1024*p.x),round(1024*p.y),round(1024*(p.z-.83)),0,0,
                         *[min(255,round(c)) for c in rgb]])
        faces.append(face)
assert len(faces)==496
with open(dest,'w') as f:json.dump(faces,f)
