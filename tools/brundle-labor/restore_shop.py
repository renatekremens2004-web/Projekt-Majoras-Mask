"""Restore the original shop layout from the last project build before Telepod."""

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from

from build_native import Builder, TABLE, romio, write_scene


SHOP = 0x0D
SCENE_SLOT = 1172
FRONT_ROOM_SLOT = 1173
PRE_TELEPOD_SHA256 = "9f41bc8e2178e907db0f63284532337c1a3dd9979c0c01c883f532e8aa5c85fc"
SHOPKEEPER = 0x1C4


def restore(builder, before):
    former_room = before.r.read(FRONT_ROOM_SLOT)
    former_scene = before.r.read(SCENE_SLOT)
    room_addresses = before.r.entries[FRONT_ROOM_SLOT][:2]
    changed_addresses = builder.r.entries[FRONT_ROOM_SLOT][:2]
    assert former_scene.count(pack(">2I", *room_addresses)) == 1
    assert builder.r.read(SCENE_SLOT).count(pack(">2I", *changed_addresses)) == 1

    # Keep the shopkeeper's overlay; it already contains the Business-Fisch.
    shopkeeper_entry = 0x109B20 + SHOPKEEPER * 32
    assert builder.code[shopkeeper_entry:shopkeeper_entry + 32] == before.code[shopkeeper_entry:shopkeeper_entry + 32]
    shopkeeper_vrom = unpack_from(">2I", before.code, shopkeeper_entry)
    slot = next(i for i, entry in enumerate(before.r.entries) if entry[:2] == shopkeeper_vrom)
    assert builder.r.read(slot) == before.r.read(slot)

    for slot, data in ((FRONT_ROOM_SLOT, former_room), (SCENE_SLOT, former_scene)):
        former_vrom = before.r.entries[slot][:2]
        assert all(
            i == slot or entry[2] in (0, 0xFFFFFFFF)
            or entry[1] <= former_vrom[0] or entry[0] >= former_vrom[1]
            for i, entry in enumerate(builder.r.entries)
        )
        builder.place(slot, data, grow=False)
        builder.entry(slot, former_vrom + builder.r.entries[slot][2:])
        assert builder.r.read(slot) == data
    write_scene(builder, SHOP, before.r.entries[SCENE_SLOT][:2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("pre_telepod_rom", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    before_bytes = args.pre_telepod_rom.read_bytes()
    assert sha256(before_bytes).hexdigest() == PRE_TELEPOD_SHA256
    builder = Builder(args.rom.read_bytes())
    restore(builder, Builder(before_bytes))
    builder.place(49, builder.code, grow=False)
    romio.repair_checksum(builder.r.data)
    args.output.write_bytes(builder.r.data)


if __name__ == "__main__":
    main()
