"""Bake the supplied squid and bone meshes as small N64 props."""
import argparse
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'brundle-labor'))
from bake_native import bake


def load_object(path, size, flat=False, lying=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix.lower() == '.obj':
        bpy.ops.wm.obj_import(filepath=str(path), forward_axis='NEGATIVE_Z', up_axis='Y')
    elif path.suffix.lower() == '.fbx':
        bpy.ops.import_scene.fbx(filepath=str(path))
    else:
        bpy.ops.import_scene.gltf(filepath=str(path))
    meshes = [mesh for mesh in bpy.context.scene.objects if mesh.type == 'MESH']
    assert meshes, path
    for mesh in meshes:
        # Keep the supplied topology for these small props.
        if len(mesh.data.polygons) > 1600:
            modifier = mesh.modifiers.new('N64 triangle budget', 'DECIMATE')
            modifier.ratio = 1450 / len(mesh.data.polygons)
    graph = bpy.context.evaluated_depsgraph_get()
    graph.update()
    geometry = bake(meshes, graph, quantize=False)
    vertices = [v for _, face in geometry['faces'] for v in face]
    if flat:
        for v in vertices:
            v[:3] = [v[0], v[2], -v[1]]
    if lying:
        for v in vertices:
            v[:3] = [v[2],v[0],-v[1]]
    axes = list(zip(*(v[:3] for v in vertices)))
    bounds = [(min(axis), max(axis)) for axis in axes]
    factor = size / (max(hi-lo for lo,hi in bounds) if flat or lying or 'skeleton' in path.stem else bounds[1][1]-bounds[1][0])
    x0 = sum(bounds[0]) / 2
    z0 = sum(bounds[2]) / 2
    for v in vertices:
        v[:3] = [round((v[0]-x0)*factor), round((v[1]-bounds[1][0])*factor), round((v[2]-z0)*factor)]
        # Keep the supplied textures distinguishable under the cave lighting.
        v[5:8] = [round(c*.90) for c in v[5:8]]
    print(path.name, len(geometry['faces']), 'triangles')
    return geometry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('squid', 'skeleton', 'bones', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    models = {
        'squid': load_object(args.squid.resolve(), 68, flat=True),
        'skeleton': load_object(args.skeleton.resolve(), 68, lying=True),
        'bones': load_object(args.bones.resolve(), 70),
    }
    args.output.write_text(json.dumps(models, separators=(',', ':')))


if __name__ == '__main__':
    main()
