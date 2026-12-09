"""Reduce the supplied meshes and bake Oggy's skinned poses for the PAL renderer."""
import json
from math import cos, pi, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'brundle-labor'))
from bake_native import bake


SHIVER_FRAMES = 8


def pose(armature, angle, action):
    bones = armature.pose.bones
    for bone in bones:
        bone.rotation_mode = 'QUATERNION'
        bone.rotation_quaternion = Quaternion()
        bone.location = (0, 0, 0)

    def rotate(name, *rotations):
        bone = bones[f'mixamorig:{name}']
        basis = bone.bone.matrix_local.to_quaternion()
        rotation = Quaternion()
        for axis, degrees in rotations:
            direction = tuple(float(name == axis) for name in "XYZ")
            rotation = Quaternion(direction, radians(degrees)) @ rotation
        bone.rotation_quaternion = basis.inverted() @ rotation @ basis

    shake = sin(angle)
    if action == 'idle':
        for side, sign in (('Left', 1), ('Right', -1)):
            rotate(side + 'Arm', ('Z', -sign * 74), ('Y', -sign * 9))
            rotate(side + 'ForeArm', ('Y', -sign * 22))
        return
    rotate('Spine', ('X', 11), ('Z', 2.4 * shake))
    rotate('Spine2', ('Z', -3.1 * shake))
    rotate('Head', ('X', 7 if action == 'eat' else -6), ('Z', 4 * sin(angle + .7)))
    for side, sign in (('Left', 1), ('Right', -1)):
        rotate(side + 'Shoulder', ('Z', sign * (4 + 2.4 * cos(angle))))
        rotate(side + 'Arm', ('Z', -sign * (65 + 4 * shake)), ('Y', -sign * 13))
        rotate(side + 'ForeArm', ('Y', -sign * (109 + 4 * cos(angle))), ('Z', sign * 11))
        rotate(side + 'Hand', ('Y', sign * 9))


def normalize(geometry, center, factor):
    for _, face in geometry['faces']:
        for vertex in face:
            vertex[:3] = [round((position - offset) * factor) for position, offset in zip(vertex[:3], center)]
    return geometry


def oggy(fbx, texture):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    armature = next(obj for obj in bpy.context.scene.objects if obj.type == 'ARMATURE')
    mesh = next(obj for obj in bpy.context.scene.objects if obj.type == 'MESH')
    armature.animation_data_clear()
    supplied_texture = bpy.data.images.load(str(texture), check_existing=False)
    for material in mesh.data.materials:
        for node in material.node_tree.nodes:
            if node.type == 'TEX_IMAGE':
                node.image = supplied_texture
    # Decimate the rest mesh first so every skinned pose uses the same topology.
    modifier = mesh.modifiers.new('N64 triangle budget', 'DECIMATE')
    modifier.ratio = .065
    deform = next(mod for mod in mesh.modifiers if mod.type == 'ARMATURE')
    mesh.modifiers.move(mesh.modifiers.find(modifier.name), mesh.modifiers.find(deform.name))
    graph = bpy.context.evaluated_depsgraph_get()
    pose(armature, 0, 'idle')
    graph.update()
    idle = bake([mesh], graph, quantize=False)
    coordinates = [v[:3] for _, face in idle['faces'] for v in face]
    floor = min(v[1] for v in coordinates)
    factor = 6400 / (max(v[1] for v in coordinates) - floor)
    frames = []
    for frame in range(SHIVER_FRAMES):
        pose(armature, 2 * pi * frame / SHIVER_FRAMES, 'shiver')
        graph.update()
        frames.append(normalize(bake([mesh], graph, quantize=False), (0, floor, 0), factor))
    frames.append(normalize(idle, (0, floor, 0), factor))
    pose(armature, pi / 3, 'eat')
    graph.update()
    frames.append(normalize(bake([mesh], graph, quantize=False), (0, floor, 0), factor))
    return frames


def chicken(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes = [mesh for mesh in bpy.context.scene.objects if mesh.type == 'MESH']
    model = bake(meshes, bpy.context.evaluated_depsgraph_get(), quantize=False)
    coordinates = [v[:3] for _, face in model['faces'] for v in face]
    lower = [min(v[i] for v in coordinates) for i in range(3)]
    upper = [max(v[i] for v in coordinates) for i in range(3)]
    center = [(low + high) / 2 for low, high in zip(lower, upper)]
    center[1] = lower[1] + 9 * max(b - a for a, b in zip(lower, upper)) / 112
    return normalize(model, center, 112 / max(b-a for a,b in zip(lower, upper)))


def main():
    rig, texture, food, output = map(lambda value: Path(value).resolve(), sys.argv[sys.argv.index('--') + 1:])
    models = {'oggy': oggy(rig, texture), 'chicken': chicken(food)}
    output.write_text(json.dumps(models, separators=(',', ':')))
    print('Triangles:', len(models['oggy'][0]['faces']), len(models['chicken']['faces']))


if __name__ == '__main__':
    main()
