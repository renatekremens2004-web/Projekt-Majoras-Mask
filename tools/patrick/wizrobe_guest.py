"""Install the Great Bay guest in the cumulative PAL 1.1 release, 5d3faf2."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from struct import pack, pack_into
from struct import unpack_from as u

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "brundle-labor"))
from build_native import Builder, append, get_command, romio, write_scene

# build_native selects the PAL toolchain before importing its MIPS reader.
# isort: split
from build import object_text

BASE = "9d158ece25444787ba63c4c957837cd496486b7dcbe973dcd7ba30a221acaa7e"
ACTOR = 0x57
VRAM = 0x80EA0000
ENTRY = 0x109B20 + ACTOR * 32
SCENE, ROOM = 1390, 1396
DIALOGUE = (
    b"Haha, und ich bin auch\x11mit von der Partie.\x10Bereite dich davor,\x11vernichtet zu werden."
)


def compile_guest(out):
    obj = out / "guest.o"
    subprocess.run(
        [
            os.environ.get("ZIG", "zig"),
            "-cc1",
            "-triple",
            "mips-unknown-unknown",
            "-target-cpu",
            "mips2",
            "-target-abi",
            "o32",
            "-mfloat-abi",
            "hard",
            "-target-feature",
            "-soft-float",
            "-target-feature",
            "+noabicalls",
            "-mrelocation-model",
            "static",
            "-emit-obj",
            "-Os",
            "-ffreestanding",
            "-Wno-incompatible-pointer-types-discards-qualifiers",
            "-fno-jump-tables",
            "-o",
            str(obj),
            "-x",
            "c",
            str(HERE / "wizrobe_guest.c"),
        ],
        check=True,
    )
    text, symbols = object_text(obj)
    data = bytearray(160) + text
    # Depend on OBJECT_WIZ. No draw callback, no enemy slot or clear flag.
    profile = append(
        data,
        pack(">HBBIHHI4I", ACTOR, 4, 0, 0x100010, 0x178, 0, 0x1E40, VRAM, VRAM + 40, VRAM + 80, 0),
        16,
    )
    for j, name in enumerate(("init", "destroy", "update", "freezeActor")):
        pc = j * 40
        # The third argument is the RAM address of the fourth wrapper.
        branch = (160 + symbols[name] - pc - 24) // 4
        assert -32768 <= branch < 32768
        pack_into(
            ">10I",
            data,
            pc,
            0x27BDFFE0,
            0xAFBF001C,
            0x04110001,
            0,
            0x27E60000 | ((120 - pc - 16) & 65535),
            0x04110000 | (branch & 65535),
            0,
            0x8FBF001C,
            0x03E00008,
            0x27BD0020,
        )
    ft = pack(">8I", profile, 32, 0, 0, 3, 0x82000010, 0x82000014, 0x82000018)
    ft += bytes(-(len(ft) + 4) % 16)
    return data + ft + pack(">I", len(ft) + 4), profile


def message(b):
    idx, text = bytearray(b.r.read(46)), bytearray(b.r.read(41))
    assert u(">H", idx, len(idx) - 24)[0] == 0x2FA5
    start = u(">I", idx, len(idx) - 12)[0] & 0xFFFFFF
    src = u(">I", idx, len(idx) - 20)[0] & 0xFFFFFF
    header = text[src : src + 11]
    header[1] = (header[1] & 15) | 0x30
    body = header + DIALOGUE + b"\x19\xbf"
    body += bytes(-len(body) % 4)
    text[start:start] = body
    idx[-16:] = b"".join(
        pack(">HHI", tid, 0, 0x07000000 + pos)
        for tid, pos in ((0x2FA6, start), (0xFFFC, start + len(body)), (0xFFFF, len(text)))
    )
    before = b.r.entries[46][1]
    for slot, raw in ((41, text), (46, idx)):
        lo, hi, phys, end = b.r.entries[slot]
        assert not end and lo + len(raw) <= min(v for v, *_ in b.r.entries if v >= hi)
        assert not any(b.source[phys + hi - lo : phys + len(raw)])
        vr = b.place(slot, raw, grow=False, compress=False)
        assert vr == (lo, lo + len(raw))
    after = b.r.entries[46][1]
    assert (after + 32768) >> 16 == (before + 32768) >> 16
    assert u(">I", b.code, 0xB2C9C)[0] == 0x25CE0000 | (before & 65535)
    pack_into(">H", b.code, 0xB2C9E, after & 65535)


def test_gate(source):
    """Reuse the South Gate only in the optional playtest build."""
    b = Builder(source)
    sc = bytearray(b.r.read(SCENE))
    off, n, p = get_command(sc, 0, 0)
    entry, _, mapping = get_command(sc, 0, 6)
    assert n == 3 and sc[mapping : mapping + 6] == bytes.fromhex("000d010d0208")
    spawns = sc[p : p + n * 16] + pack(">H6hH", 0, 1080, -690, -2210, 7, -32768, 127, 0xDFF)
    sc[off + 1] += 1
    pack_into(">I", sc, off + 4, 0x02000000 | append(sc, spawns, 4))
    ids = sc[mapping : mapping + n * 2] + bytes((n, 5))
    pack_into(">I", sc, entry + 4, 0x02000000 | append(sc, ids, 4))
    write_scene(b, 0x49, b.place(SCENE, sc))
    assert b.code[0x11F6D4:0x11F6D8].hex() == "2d064102"
    pack_into(">BBH", b.code, 0x11F6D4, 0x49, n, 0x0102)
    b.place(49, b.code, grow=False)
    romio.repair_checksum(b.r.data)
    return bytes(b.r.data)


def install(b, out):
    message(b)
    # Only the role-6 owl ejection path. 0x800B670C changes the simulation
    # step in PAL 1.1. Passing an owl pointer to it stalls the resumed fight.
    lo, _, phys, end = b.r.entries[8]
    addr = phys + u(">I", b.code, 0x109B20 + 0x52 * 32)[0] - lo + 0x5DEC
    assert not end and u(">I", b.r.data, addr)[0] == 0x3619670C
    pack_into(">H", b.r.data, addr + 2, 0x6490)
    wiz = b.r.read(332)
    assert u(">I", wiz, 0x231C)[0] == 0x27BDFFE8 and u(">I", wiz, 0x2368)[0] == 0x27BDFFD0
    assert b.code[ENTRY : ENTRY + 32] == bytes(32)
    sc, room = bytearray(b.r.read(SCENE)), bytearray(b.r.read(ROOM))
    _, _, rooms = get_command(sc, 0, 4)
    pos = rooms + 5 * 8
    assert u(">2I", sc, pos) == b.r.entries[ROOM][:2]
    at, n, ptr = get_command(room, 0, 11)
    assert n == 25 and 0x178 not in u(">25H", room, ptr)
    objects = room[ptr : ptr + n * 2] + pack(">H", 0x178)
    room[at + 1] += 1
    pack_into(">I", room, at + 4, 0x03000000 | append(room, objects, 4))
    at, n, ptr = get_command(room, 0, 1)
    entries = room[ptr : ptr + 16 * n]
    assert (
        u(">H", entries, len(entries) - 16)[0] == 0x52
        and u(">H", entries, len(entries) - 2)[0] == 6
    )
    entries += pack(">H6hH", ACTOR, 1100, -690, -2280, 7, 127, 127, 6)
    room[at + 1] += 1
    pack_into(">I", room, at + 4, 0x03000000 | append(room, entries, 4))
    overlay, profile = compile_guest(out)
    # One uncompressed DMA record with disjoint room and overlay ranges.
    split = append(room, overlay, 16)
    start, end = b.place(ROOM, room, compress=False)
    pack_into(">2I", sc, pos, start, start + split)
    pack_into(
        ">8I", b.code, ENTRY, start + split, end, VRAM, VRAM + len(overlay), 0, VRAM + profile, 0, 0
    )
    write_scene(b, 0x49, b.place(SCENE, sc))
    b.place(49, b.code, grow=False)
    romio.repair_checksum(b.r.data)
    (out / "final.z64").write_bytes(b.r.data)
    print(
        json.dumps(
            {
                "profile": profile,
                "overlay": len(overlay),
                "files": b.report["files"],
                "sha256": hashlib.sha256(b.r.data).hexdigest(),
            }
        )
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--test-gate", action="store_true")
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    source = args.source.read_bytes()
    assert hashlib.sha256(source).hexdigest() == BASE
    install(Builder(source), args.output)
    if args.test_gate:
        (args.output / "suedtor.z64").write_bytes(
            test_gate((args.output / "final.z64").read_bytes())
        )
