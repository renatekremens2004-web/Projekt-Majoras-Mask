"""Build the native Brundle quest on the restored-shop PAL music build."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import pack, pack_into, unpack_from

from PIL import Image

from build_native import (
    BASE, CLEAN, HERE, SPRING, WINTER, Builder, add_exterior_room, append, command,
    cumulative_patch, door, exterior_scene, headers, make_lab_scene, model,
    romio, segment_ptr, wrap_dl, write_scene,
)
from build import object_text
from yaz import encode as yaz
import quest_dialogue


ACTOR = 0x30
ACTOR_SLOT = 1571
ROOM_SLOT = 1579
QUEST_BASE = "89d6a76f1cea1525c8f41ea625a2cc9a10f04ad9bd08cda9ee5fd6e1d9732670"
SETUPS = ((WINTER, 0x31, 1580), (SPRING, 0x3A, 1581))
ASSETS = HERE.parents[1] / "assets"


def matrix(rows):
    fixed = [round(rows[row][column] * 65536) for column in range(4) for row in range(4)]
    return pack(">16h16H", *(value >> 16 for value in fixed), *(value & 65535 for value in fixed))


def corpse_model():
    assets = ASSETS / "Telepod"
    corpse = json.loads((assets / "fly.json").read_text())
    with Image.open(assets / "fly.jpg") as source:
        texture = source.convert("RGBA").resize((32, 32), Image.Resampling.LANCZOS)
    floor = min(v[3] for _, face in corpse["triangles"] for v in face)
    faces = [("body", [(round(-v[4]), round(v[3] - floor), round(v[2]), round(v[0] * 1024),
                       round((1 - v[1]) * 1024), 255, 255, 255) for v in face])
             for _, face in corpse["triangles"]]
    return {"materials": {"body": [texture.tobytes().hex(), [255, 255, 255]]}, "faces": faces}


def actor_entry(role, x, y, z):
    return pack(">H6hH", ACTOR, x, y, z, 7, 127, 127, role)


def lab_room(geometry, fly):
    room = bytearray(7 * 8)
    cache = {}

    def compile_model(source):
        return segment_ptr(3, model(room, source, cache))

    fixtures = compile_model(geometry["room"])
    seth = [compile_model(pose) for pose in geometry["seth"]]
    parts = [compile_model(part) for part in geometry["pod"]]
    poses = []
    unchanged = [all(pose[index] == geometry["doors"][0][index] for pose in geometry["doors"])
                 for index in range(len(parts))]
    for pose in geometry["doors"]:
        commands = []
        for static, part, transform in zip(unchanged, parts, pose):
            if not static:
                address = segment_ptr(3, append(room, matrix(transform), 16))
                commands.append((0xDA380000, address))
            commands.append((0xDE000000, part))
            if not static:
                commands.append((0xD8380002, 64))
        poses.append(segment_ptr(3, wrap_dl(room, commands)))
    fly_draws = [compile_model({"materials": fly["materials"], "faces": faces})
                 for faces in (fly["body_faces"], *fly["wing_frames"])]
    corpse = compile_model(corpse_model())

    shape = append(room, bytes(12))
    display = append(room, pack(">2I", fixtures, 0), 8)
    pack_into(">BB2xII", room, shape, 0, 1, segment_ptr(3, display), segment_ptr(3, display + 8))
    actors = door(-100, 0, 200, 180, 0) + b"".join((
        actor_entry(0, -95, 0, 80),
        actor_entry(1, -130, 0, 111),
        actor_entry(2, -31, 35, 61),
        actor_entry(3, -72, 0, -72),
        actor_entry(4, 118, 0, -72),
        actor_entry(5, 118, 0, 42),
    ))
    actor = append(room, actors)
    commands = [
        command(0x16, 0, 4), command(0x08), command(0x12, 0, 0x01010000),
        command(0x10, 0, 0xFFFF0300), command(0x0A, 0, segment_ptr(3, shape)),
        command(1, len(actors) // 16, segment_ptr(3, actor)), command(0x14),
    ]
    room[:len(commands) * 8] = b"".join(commands)
    return room, [*seth, *fly_draws, *poses, corpse]


def overlay(builder, obj, models, dialogues, terminal_text):
    # QuestInfo in quest_actor.c stores Seth, the fly, the door poses and the corpse.
    assert len(models) == 7 + 5 + 23 + 1
    code, symbols = object_text(obj)
    text_end = (160 + len(code) + 15) & ~15
    data = bytearray(text_end)
    data[160:160 + len(code)] = code
    profile = append(data, bytes(32), 16)
    model_table = pack(f">{len(models)}I", *models)
    info = append(data, model_table + bytes(24) + pack(">H2x", terminal_text), 16)
    collider = bytearray(44)
    # Cylinder, player AC only, no attack or physical body shove.
    collider[:6] = bytes([0, 0, 0x09, 0, 0, 1])
    pack_into(">I", collider, 0x14, 0xFFFFFFFF)
    collider[0x1D] = 1
    pack_into(">3h", collider, 0x20, 10, 20, -10)
    data.extend(collider)
    for index, (text_id, script) in enumerate(dialogues):
        offset = append(data, script)
        pack_into(">I", data, info + len(model_table) + index * 4, offset - info)
        pack_into(">H", data, info + len(model_table) + 16 + index * 2, text_id)

    vram = 0x80E00000
    for index, name in enumerate(("init", "destroy", "update", "draw")):
        origin = index * 40
        argument = info - (origin + 16)
        branch = ((160 + symbols[name] - origin - 24) // 4) & 0xFFFF
        words = [0x27BDFFE0, 0xAFBF001C, 0x04110001, 0, 0x27E60000 | argument,
                 0x04110000 | branch, 0, 0x8FBF001C, 0x03E00008, 0x27BD0020]
        pack_into(">10I", data, origin, *words)
    pack_into(">HBBIHHI4I", data, profile, ACTOR, 4, 0, 0x30, 1, 0, 0x1C0,
              *(vram + index * 40 for index in range(4)))
    data.extend(bytes(-len(data) % 16))
    relocations = [0x82000000 | (profile - text_end + index) for index in (16, 20, 24, 28)]
    footer = pack(">9I", text_end, len(data) - text_end, 0, 0, 4, *relocations)
    footer += bytes(-(len(footer) + 4) % 16)
    data.extend(footer + pack(">I", len(footer) + 4))

    actor_table = 0x109B20 + ACTOR * 32
    assert unpack_from(">2I", builder.code, actor_table) == builder.r.entries[ACTOR_SLOT][:2]
    vrom = builder.place(ACTOR_SLOT, data, grow=False)
    pack_into(">8I", builder.code, actor_table, *vrom, vram, vram + len(data), 0, vram + profile, 0, 0)


def write_core_and_bank(builder, bank):
    rom = builder.r
    bank_start = rom.entries[41][2]
    old_core = rom.entries[49]
    assert bank_start + rom.entries[41][1] - rom.entries[41][0] == old_core[2]
    bank = bank.ljust((len(bank) + 15) & ~15, b"\0")
    core = yaz(bytes(builder.code))
    core = core.ljust((len(core) + 15) & ~15, b"\0")
    core_start = bank_start + len(bank)
    end = core_start + len(core)
    assert end <= len(rom.data) and romio.decode_yaz0(core) == bytes(builder.code)
    assert end <= old_core[3] or not any(rom.data[old_core[3]:end])
    for slot, entry in enumerate(rom.entries):
        if slot not in (41, 49) and entry[2] not in (0, 0xFFFFFFFF):
            assert (entry[3] or entry[2] + entry[1] - entry[0]) <= bank_start or entry[2] >= end
    rom.data[bank_start:end] = bank + core
    if end < old_core[3]:
        rom.data[end:old_core[3]] = bytes(old_core[3] - end)
    builder.entry(41, (rom.entries[41][0], rom.entries[41][0] + len(bank), bank_start, 0))
    builder.entry(49, (*old_core[:2], core_start, end))


def install(builder, exterior_base, geometry, exterior, fly, actor):
    rom = builder.r
    room, models = lab_room(geometry, fly)
    lab_vrom = builder.place(ROOM_SLOT, room)
    for index, (exterior_setup, lab_id, lab_slot) in enumerate(SETUPS):
        scene, scene_slot, room_slot = exterior_setup
        landscape = bytearray(exterior_base.r.read(scene_slot))
        exterior_room = bytearray(exterior_base.r.read(room_slot))
        old = exterior_base.r.entries[room_slot][:2]
        exits = exterior_scene(landscape, old, old, 0x1600 + (index << 4))
        assert len(exits) == 1
        exterior_vrom = builder.place(room_slot, add_exterior_room(exterior_room, exterior, index == 0, exits.pop()))
        for _, op, count, ptr in headers(landscape, 2):
            if op == 4:
                for number in range(count):
                    address = (ptr & 0xFFFFFF) + number * 8
                    if unpack_from(">2I", landscape, address) == old:
                        pack_into(">2I", landscape, address, *exterior_vrom)
        write_scene(builder, scene, builder.place(scene_slot, landscape))

        lab = make_lab_scene(lab_vrom, 0x1800 + (index << 4), rom.read(1172), pod_scale=geometry["pod_scale"])
        lab[6:8] = rom.read(lab_slot)[6:8]  # approved Synth-Lead audio settings
        write_scene(builder, lab_id, builder.place(lab_slot, lab))
    dialogues, terminal_text, bank = quest_dialogue.install(builder)
    overlay(builder, actor, models, dialogues, terminal_text)
    write_core_and_bank(builder, bank)
    romio.repair_checksum(rom.data)
    return len(room)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("rom", "exterior_base", "exterior", "baked", "actor", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--clean-rom", type=Path)
    parser.add_argument("--previous-bps", type=Path)
    args = parser.parse_args()
    before = Builder(args.exterior_base.read_bytes())
    assert sha256(before.source).hexdigest() == BASE
    builder = Builder(args.rom.read_bytes())
    assert sha256(builder.source).hexdigest() == QUEST_BASE
    exterior = {name: json.loads((args.exterior / f"{name}.json").read_text()) for name in ("exterior", "snow")}
    fly = json.loads((ASSETS / "Brundle-Labor-Innenraum/Fliege.json").read_text())
    args.output.mkdir(exist_ok=True, parents=True)
    size = install(builder, before, json.loads(args.baked.read_text()), exterior, fly, args.actor)
    target = bytes(builder.r.data)
    assert len(target) == 64 * 1024 * 1024
    (args.output / "test.z64").write_bytes(target)
    print(json.dumps({"romSha256": sha256(target).hexdigest(), "labRoomBytes": size}))
    if args.clean_rom:
        assert args.previous_bps
        clean = romio.canonical_rom(args.clean_rom.read_bytes())
        assert sha256(clean).hexdigest() == CLEAN
        prior = args.previous_bps.read_bytes()
        assert romio.apply_bps(clean, prior) == builder.source
        patch = cumulative_patch(clean, prior, builder.source, target)
        (args.output / "Brundle-Teleportationsquest.bps").write_bytes(patch)


if __name__ == "__main__":
    main()
