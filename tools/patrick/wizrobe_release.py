"""Reapply both cumulative BPS files and check encounter and entrance isolation."""

import hashlib
import json
import sys
from pathlib import Path
from struct import unpack_from as u

from wizrobe_guest import (
    BASE,
    DIALOGUE,
    ENTRY,
    ROOM,
    SCENE,
    Builder,
    get_command,
    romio,
)

# isort: split
from export_bps import cumulative_patch

PAL = "f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297"
SOUTH = 0x11F6D4


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(old, game, test):
    assert len(old.r.entries) == len(game.r.entries)
    changed = []
    for j, (a, b) in enumerate(zip(old.r.entries, game.r.entries)):
        if a != b or (
            a[2] not in (0, 0xFFFFFFFF)
            and old.source[a[2] : a[3] or a[2] + a[1] - a[0]]
            != game.source[a[2] : a[3] or a[2] + a[1] - a[0]]
        ):
            changed.append(j)
    assert set(changed) <= {0, 2, 8, 41, 46, 49, ROOM, SCENE}, changed
    assert old.r.read(332) == game.r.read(332) and old.r.read(125) == game.r.read(125)
    edits = [j for j, (a, b) in enumerate(zip(old.r.read(8), game.r.read(8))) if a != b]
    assert edits == [0x3E480 + 0x5DEE, 0x3E480 + 0x5DEF]
    assert game.code[SOUTH : SOUTH + 4].hex() == ("49030102" if test else "2d064102")
    code = bytearray(game.code)
    for start, length in ((ENTRY, 32), (0xB2C9E, 2), (0x11E980 + 0x49 * 16, 8), (SOUTH, 4)):
        code[start : start + length] = old.code[start : start + length]
    assert code == old.code
    sc = game.r.read(SCENE)
    room = game.r.read(ROOM)
    _, _, rooms = get_command(sc, 0, 4)
    start, split = u(">II", sc, rooms + 5 * 8)
    assert (start, u(">I", game.code, ENTRY + 4)[0]) == game.r.entries[ROOM][:2]
    assert split == u(">I", game.code, ENTRY)[0]
    for op, size, last in ((1, 16, 0x57), (11, 2, 0x178)):
        a, n, ptr = get_command(room, 0, op)
        prev = old.r.read(ROOM)
        _, k, p = get_command(prev, 0, op)
        assert n == k + 1 and room[ptr : ptr + size * k] == prev[p : p + size * k]
        assert u(">H", room, ptr + size * k)[0] == last
        assert ptr + n * size <= split - start
    _, n, spawns = get_command(sc, 0, 0)
    _, _, mapping = get_command(sc, 0, 6)
    assert n == (4 if test else 3)
    assert sc[mapping : mapping + 6] == bytes.fromhex("000d010d0208")
    if test:
        assert sc[mapping + 6 : mapping + 8] == bytes((3, 5))
        assert u(">3h", sc, spawns + 3 * 16 + 2) == (1080, -690, -2210)
    idx = game.r.read(46)
    assert idx[:-24] == old.r.read(46)[:-16]
    assert u(">H", idx, len(idx) - 24)[0] == 0x2FA6
    pos = u(">I", idx, len(idx) - 20)[0] & 0xFFFFFF
    end = u(">I", idx, len(idx) - 12)[0] & 0xFFFFFF
    msg = game.r.read(41)
    assert msg[:pos] + msg[end:] == old.r.read(41)
    assert msg[pos + 11 : end].rstrip(b"\0") == DIALOGUE + b"\x19\xbf"
    return changed


if __name__ == "__main__":
    clean, base_patch, work, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    clean = clean.read_bytes()
    base_patch = base_patch.read_bytes()
    assert digest(clean) == PAL
    base = romio.apply_bps(clean, base_patch)
    assert digest(base) == BASE
    old = Builder(base)
    reports = {}
    for test, name in (
        (False, "Projekt-Aktuell-Wizrobe-Gekko-PAL11"),
        (True, "Wizrobe-Gekko-Suedtor-PAL11"),
    ):
        data = (work / ("suedtor.z64" if test else "final.z64")).read_bytes()
        changed = verify(old, Builder(data), test)
        assert romio.cic6105(data) == u(">2I", data, 16)
        patch = cumulative_patch(clean, base_patch, base, data)
        file = out / (name + ".bps")
        file.write_bytes(patch)
        assert romio.apply_bps(clean, file.read_bytes()) == data
        reports[file.name] = {
            "sha256": digest(patch),
            "result": digest(data),
            "changedDMA": changed,
            "exactRoundtrip": True,
            "cic6105": True,
        }
        print(file.name, reports[file.name], flush=True)
    (out / "BPS.json").write_text(json.dumps(reports, indent=2) + "\n")
