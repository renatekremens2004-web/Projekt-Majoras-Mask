"""Bake shared pod meshes, original door poses and Seth's native poses."""

import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake_native import ASSETS, bake

SETH_HEIGHT = 62
SETH_ORIGIN = (-95, 0, 80)
POD_ORIGIN = (-72, 0, -72)
POD_SCALE = 0.8
POD_POSES = 23
POD_DECIMATION = (0.145, 0.155, 0.135, 0.67, 0.67, 0.67, 1)


def localize(geometry, origin, scale=1):
    for _, face in geometry["faces"]:
        for vertex in face:
            vertex[:3] = [round((p - c) * scale) for p, c in zip(vertex[:3], origin)]
    return geometry


def bake_pod(pods, graph):
    parts = []
    for pod, ratio in zip(pods, POD_DECIMATION):
        if ratio < 1:
            modifier = pod.modifiers.new("N64 pod triangle budget", "DECIMATE")
            modifier.ratio = ratio
            graph.update()
        part = localize(bake([pod], graph), POD_ORIGIN, POD_SCALE)
        # Retain the indicator colors. Cool the formerly blown-out window
        # and lift the charcoal shell so the open door is easier to read.
        for material, face in part["faces"]:
            if material in ("Material_2_001", "Material_4"):
                tint = (0.53, 0.66, 0.76)
            elif part["materials"][material][1] == [43, 43, 43]:
                tint = (1.22, 1.27, 1.31)
            else:
                continue
            for vertex in face:
                vertex[5:8] = [min(255, round(value * gain)) for value, gain in zip(vertex[5:8], tint)]
        parts.append(part)
    return parts


def main():
    output = Path(sys.argv[sys.argv.index("--") + 1])
    output.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.open_mainfile(
        filepath=str(ASSETS / "Brundle-Labor-Innenraum/Modell/Brundle-Labor-Innenraum.blend"),
        load_ui=False, use_scripts=False,
    )
    scene = bpy.context.scene
    scene.frame_set(1)
    objects = [obj for obj in scene.objects if obj.type == "MESH" and not obj.hide_render]
    pods = [scene.objects[f"Telepod A — Teil {index}"] for index in range(7)]
    seth = next(obj for obj in objects if obj.name.startswith("Seth Brundle"))
    terminal = scene.objects["Terminal — vollstaendiges geliefertes Modell"]
    terminal.scale *= 0.88
    terminal.location.x -= 0.06
    bpy.context.view_layer.update()
    fixtures = [obj for obj in objects if obj != seth and
                not obj.name.startswith(("Telepod ", "Eingangstuer"))]
    graph = bpy.context.evaluated_depsgraph_get()
    room = bake(fixtures, graph)
    pod_parts = bake_pod(pods, graph)
    closed = [pod.matrix_world.inverted() for pod in pods]
    to_game = Matrix(((50, 0, 0, 0), (0, 0, 50, 0), (0, -50, 0, 0), (0, 0, 0, 1)))
    to_local = Matrix.Scale(POD_SCALE, 4) @ Matrix.Translation(tuple(-v for v in POD_ORIGIN)) @ to_game
    from_local = to_local.inverted()
    doors = []
    for index in range(POD_POSES):
        frame = 1 + 59 * index / (POD_POSES - 1)
        scene.frame_set(int(frame), subframe=frame - int(frame))
        doors.append([list(map(list, to_local @ pod.matrix_world @ prior @ from_local))
                      for pod, prior in zip(pods, closed)])

    scene.frame_set(1)
    rig = seth.parent
    base = bake([seth], graph)
    base_y = [v[1] for _, f in base["faces"] for v in f]
    native_origin = (SETH_ORIGIN[0], min(base_y), SETH_ORIGIN[2])
    shape_scale = SETH_HEIGHT / (max(base_y) - min(base_y))
    seth_poses = [localize(base, native_origin, shape_scale)]
    with bpy.data.libraries.load(str(ASSETS / "Seth-Brundle/Modell/Seth-Brundle.blend")) as (source, target):
        target.actions = [next(name for name in source.actions if name.startswith("GoldenEye — laufen"))]
    rig.animation_data.action = target.actions[0]
    start, end = rig.animation_data.action.frame_range
    for index in range(6):
        scene.frame_set(round(start + (end - start) * index / 6))
        pose = bake([seth], graph)
        floor = min(v[1] for _, f in pose["faces"] for v in f)
        seth_poses.append(localize(pose, (native_origin[0], floor, native_origin[2]), shape_scale))

    data = {"room": room, "pod": pod_parts, "pod_scale": POD_SCALE, "doors": doors, "seth": seth_poses}
    (output / "quest.json").write_text(json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    main()
