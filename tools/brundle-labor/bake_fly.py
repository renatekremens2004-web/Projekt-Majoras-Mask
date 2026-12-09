"""Bake the supplied fly geometry and wing poses for the laboratory actor."""

import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake_native import bake


def main():
    source, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    meshes = [obj for obj in scene.objects if obj.type == "MESH"]
    assert len(meshes) == 14
    assert all(obj.animation_data.action.name.startswith("Fly *") for obj in meshes)
    wings = [obj for obj in meshes if obj.name in {"part_07", "part_08", "part_09", "part_10"}]
    body = [obj for obj in meshes if obj not in wings]

    # Store vertex positions in eighths of a world unit to keep the fine legs.
    # At full wingspan, the model is about 28 world units wide.
    units = 88
    scene.frame_set(0)
    base = bake(body, bpy.context.evaluated_depsgraph_get(), units=units)
    frames = []
    for frame in (0, 1, 2, 4):
        scene.frame_set(frame)
        wings_frame = bake(wings, bpy.context.evaluated_depsgraph_get(), units=units)
        base["materials"].update(wings_frame["materials"])
        frames.append(wings_frame["faces"])
    data = {
        "source": "3D Movie Maker – Fly.gltf",
        "vertex_scale": 0.125,
        "body_faces": base["faces"],
        "wing_frames": frames,
        "materials": base["materials"],
    }
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(json.dumps(data, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
