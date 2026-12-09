"""Bake the two placed mountain exteriors and one shared laboratory room."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
TEXTURE_SIZE = 32


def rgb(color):
    return [int(np.clip(round(255 * (12.92 * c if c < .0031308 else 1.055 * c**(1 / 2.4) - .055)), 0, 255))
            for c in color[:3]]


def material_info(material):
    nodes = material.node_tree.nodes
    texture = next((node for node in nodes if node.type == 'TEX_IMAGE' and node.image), None)
    if texture:
        image = texture.image.copy()
        image.scale(TEXTURE_SIZE, TEXTURE_SIZE)
        pixels = np.array(image.pixels[:]).reshape((TEXTURE_SIZE, TEXTURE_SIZE, 4))
        payload = np.rint(np.clip(pixels[::-1], 0, 1) * 255).astype(np.uint8).tobytes().hex()
        bpy.data.images.remove(image)
        return payload, [255, 255, 255]
    node = next((node for node in nodes if node.type in {'BSDF_PRINCIPLED', 'BSDF_GLASS', 'EMISSION'}), None)
    color = node.inputs['Base Color' if node.type == 'BSDF_PRINCIPLED' else 'Color'].default_value if node else material.diffuse_color
    return None, rgb(color)


def bake(objects, depsgraph, use_exterior_coords=False, simplify=False, units=50, quantize=True):
    materials, faces = {}, []
    for obj in objects:
        if simplify and len(obj.data.polygons) > 500:
            modifier = obj.modifiers.new('N64 simplification', 'DECIMATE')
            modifier.ratio = .213
            depsgraph.update()
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        mesh.calc_loop_triangles()
        uv = mesh.uv_layers.active
        normals = evaluated.matrix_world.to_3x3().inverted().transposed()
        for triangle in mesh.loop_triangles:
            material = mesh.materials[triangle.material_index]
            if material.name not in materials:
                materials[material.name] = material_info(material)
            texture, base_color = materials[material.name]
            corners = []
            for index in triangle.loops:
                vert = mesh.vertices[mesh.loops[index].vertex_index]
                x, y, z = evaluated.matrix_world @ vert.co
                point = [x * units, z * units, -y * units]
                if quantize:
                    point = [round(value) for value in point]
                if use_exterior_coords:
                    point[0] -= 390
                    point[2] += 600
                u, v = uv.data[index].uv if uv else (0, 0)
                color = base_color
                if not texture:
                    normal = (normals @ mesh.corner_normals[index].vector).normalized()
                    brightness = .70 + .32 * max(0, normal.dot(Vector((-.3, -.5, .81))))
                    color = [min(255, round(c * brightness)) for c in color]
                corners.append([*point, round(u * 1024), round((1 - v) * 1024), *color])
            faces.append([material.name, corners])
        evaluated.to_mesh_clear()
    return {'materials': materials, 'faces': faces}


def main():
    out = Path(sys.argv[sys.argv.index('--') + 1])
    out.mkdir(parents=True, exist_ok=True)

    def save(filename, data):
        (out / filename).write_text(json.dumps(data, separators=(',', ':')))

    bpy.ops.wm.open_mainfile(filepath=str(ASSETS/'Brundle-Labor-Haus/Bergdorf/Brundle-Labor-Haus-Bergdorf.blend'),
                            load_ui=False, use_scripts=False)
    winter = bpy.data.scenes['Bergdorf · Winter']
    bpy.context.window.scene = winter
    depsgraph = bpy.context.evaluated_depsgraph_get()
    choices = ['Kakariko-Haus-Original', 'Niedriger Steinsockel', 'Freier Tritt vor der Tür']
    save('exterior.json', bake([winter.objects[key] for key in choices], depsgraph, True))
    save('snow.json', bake([winter.objects['Dachauflage · Winter']], depsgraph, True))

    bpy.ops.wm.open_mainfile(
        filepath=str(ASSETS/'Brundle-Labor-Innenraum/Modell/Brundle-Labor-Innenraum.blend'),
        load_ui=False, use_scripts=False)
    bpy.context.scene.frame_set(1)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH' and not obj.hide_render]
    room_objects = [obj for obj in objects if not obj.name.startswith(('Telepod ', 'Eingangstuer'))]
    save('lab.json', bake(room_objects, depsgraph))
    save('pod.json', bake([obj for obj in objects if obj.name.startswith('Telepod A')], depsgraph, simplify=True))


if __name__ == '__main__':
    main()
