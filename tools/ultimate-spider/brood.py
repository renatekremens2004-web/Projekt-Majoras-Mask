"""Install the brood encounter over the released ac7cbeb PAL V4 build."""
import argparse
import json
from pathlib import Path
from struct import pack, pack_into, unpack_from

from victory import Builder, append, compile_text, overlay, romio, sha
import brood_mesh

BASE = 'd71f13b1d3286b0cb050a223da4b49b625cdfda9487cc120c60cccb2aa0ebf5c'
ACTOR = 0x109B20 + 0x56 * 32
SLOT = 1565
PHYSICAL = 0x05A00000
ORIGINAL_ROW = (0x0460E000, 0x0460E1E0, 0x020E0000, 0)
OLD_INFO_SIZE = 156
BANK_START = 0x3000
CODE_OFFSET = 0x3B00


def actor_parts(builder, slot):
    vrom, end, base, limit, _, profile = unpack_from('>6I', builder.code, ACTOR)
    a, z, _, compressed = builder.r.entries[slot]
    assert not compressed and a <= vrom < end <= z
    assert base == 0x80e10000 and limit - base == end - vrom
    raw = builder.r.read(slot)[vrom-a:end-a]
    assert raw[-4:] == pack('>I', 48)
    profile -= base
    info = 16 + unpack_from('>h', raw, 18)[0]
    assert info == profile + 32 and 160 <= profile < len(raw)-48-32
    return raw[profile:info], raw[info:-48]


def check_space(builder, length):
    """Only unreferenced, zero-filled physical space and unused virtual space."""
    rows = builder.r.entries
    assert rows[SLOT] == ORIGINAL_ROW
    start = ORIGINAL_ROW[0]
    assert PHYSICAL + length <= len(builder.source)
    assert not any(builder.source[PHYSICAL:PHYSICAL+length])
    for index, (v, z, p, q) in enumerate(rows):
        if index != SLOT:
            assert z <= start or v >= start + length, ('VROM overlap', index)
        if p not in (0, 0xffffffff):
            assert (q or p+z-v) <= PHYSICAL or p >= PHYSICAL+length, ('ROM overlap', index)


def install(src, out):
    instance = 7040
    out.mkdir(parents=True, exist_ok=True)
    b = Builder(src.read_bytes())
    meta = json.loads(src.with_name('build.json').read_text())
    assert sha(b.source) == meta['targetSHA256'] == BASE
    assert meta['musicRevision'] == 9 and meta['jingleRevision'] == 4
    profile, info = actor_parts(b, 8)
    assert unpack_from('>I', profile, 12)[0] == meta['instanceBytes'] == 7040

    # Slot 8 ends 336 bytes before the field room. Keep it intact, including
    # every old audio address and all giant geometry. Slot 1565 is a small
    # uncompressed overlay with a large unused VROM range after it. Duplicate
    # its original prefix verbatim, keeping even the old physical copy intact.
    start, mesh_vrom, _, _ = ORIGINAL_ROW
    payload = bytearray(b.r.read(SLOT))
    mesh, offsets, report = brood_mesh.build(b)
    assert len(offsets) == 4 and len(set(offsets)) == 4
    assert all(0 <= n < len(mesh) and not n % 8 for n in offsets)
    # During phase 11 the actor reuses the upper part of its pose buffer.
    # Load the four display lists and the position-independent MIPS code
    # together, keeping the startup allocation below the field arena limit.
    code, symbols = compile_text('brood_code', out, ('-DSPIDER_BROOD',))
    entries = [CODE_OFFSET+symbols[name] for name in ('broodUpdate','drawBrood')]
    assert len(mesh) <= CODE_OFFSET and all(CODE_OFFSET <= pc < CODE_OFFSET+len(code) for pc in entries)
    bank = mesh.ljust(CODE_OFFSET, b'\0') + code
    bank += bytes(-len(bank)%16)
    assert BANK_START+len(bank) <= unpack_from('>I', info, 12)[0]
    bank_at = append(payload, bank, 16)
    assert start + bank_at == mesh_vrom
    info = info[:OLD_INFO_SIZE] + pack('>8I', mesh_vrom, len(bank), *offsets, *entries)
    data, profile_at = overlay(info, profile, out, ('-DSPIDER_BROOD',))
    # In the guaranteed-encounter PAL startup test the overlay and actor
    # shared a 23,984-byte block. Leave room for both allocation headers.
    assert len(data) + instance + 32 <= 23984, 'Termina startup arena exhausted'
    vrom = start + append(payload, data, 16)
    end = start + len(payload)
    check_space(b, len(payload))
    b.r.data[PHYSICAL:PHYSICAL+len(payload)] = payload
    b.entry(SLOT, (start, end, PHYSICAL, 0))
    base = 0x80e10000
    pack_into('>6I', b.code, ACTOR, vrom, end, base, base+len(data), 0, base+profile_at)
    b.place(49, b.code, grow=False)
    romio.repair_checksum(b.r.data)
    (out/'final.z64').write_bytes(b.r.data)
    meta.update(baseSHA256=BASE, targetSHA256=sha(b.r.data), overlaySlot=SLOT,
                overlayVrom=vrom, overlayBytes=len(data), instanceBytes=instance, health=60,
                brood=dict(phase=11, triggerHP=36, waves=[16,8], meshVrom=mesh_vrom,
                           meshBytes=len(mesh), meshSHA256=sha(mesh), displayOffsets=list(offsets),
                           bankBytes=len(bank), codeOffset=CODE_OFFSET, codeBytes=len(code),
                           codeSHA256=sha(code), updateEntry=entries[0], drawEntry=entries[1],
                           model=report))
    (out/'build.json').write_text(json.dumps(meta, indent=2)+'\n')
    print(meta['targetSHA256'], 'overlay', len(data), 'mesh', len(mesh), 'instance', instance)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='V4 final.z64 alongside its build.json')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    install(args.source, args.output)
