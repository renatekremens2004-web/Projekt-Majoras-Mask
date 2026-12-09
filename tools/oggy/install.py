"""Install Oggy and the chicken over the native PAL Don Gero quest actors."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack, pack_into, unpack_from
import sys

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS / 'brundle-labor'))
from build_native import Builder, CLEAN, append, cumulative_patch, model, romio
from build_quest import write_core_and_bank
from quest_dialogue import text_body

from build import object_text


BASE = 'baf2d30bcf87b863285099f5f9971bc62a7898c569cc6809f32310068058e95a'
LINES = {
    0xD5E: 'Der Typ da sieht ganz schön hungrig aus.',
    0xD5F: 'Schau nach oben!',
    0xD60: 'Er zittert am ganzen Körper.',
    0xD61: 'Wir könnten ihm etwas zu essen bringen.',
    0xD62: 'Oggy sieht immer noch ziemlich hungrig aus.',
    0xD63: 'Ein Hühnchen würde ihm bestimmt schmecken.',
    0xD64: 'Ich glaube, darauf hatte er keinen Appetit.',
    0xD65: 'Versuch es mit etwas Essbarem.',
    0xD66: 'Schau, das Hühnchen hat er sofort bemerkt!',
    0xD67: 'Na los, lass es dir schmecken, Oggy!',
    0xD68: 'Das hat ihm gutgetan.',
    0xD69: 'Er kommt zu uns runter!',
    0xD6A: 'Oggy geht es schon viel besser.',
    0xD6B: 'Schau, er hat dich erkannt!',
    0xD6C: 'Das Hühnchen war genau das Richtige.',
    0xD6D: 'Er möchte dir etwas geben.',
    0xD6E: 'Oggy geht es dank dir wieder gut.',
    0xD6F: 'Schau, er hat ein Geschenk für dich!',
    0xD70: 'Oggy schenkt dir seine Don-Gero-Maske. Damit kannst du einen Froschchor dirigieren!',
    0xD71: 'Dazu müssen wir die Frösche erst finden.',
    0xD72: 'Oggy macht sich auf den Heimweg.',
    0xD73: 'Die Maske hast du schon.',
    0xD74: 'Diesmal hat Oggy Rubine für dich.',
    0xD75: 'Da geht er wieder hinunter ins Dorf.',
    0xD89: 'Er hat deine Maske bemerkt!',
    0xD8A: 'Schau, er möchte dir etwas geben.',
    0xD8B: 'Oggy kehrt ins Dorf zurück.',
}


def install_dialogue(builder):
    bank = builder.r.read(41)
    table = builder.r.read(46)
    template = (TOOLS / 'joko-klaas/font_widths.h').read_text()
    template = template.split('sNESFontWidths[160] = {')[1].split('}')[0]
    widths = [int(float(s) * .75)
              for s in re.findall(r'([0-9.]+)f', re.sub(r'/\*.*?\*/|//[^\n]*', '', template, flags=re.S))]
    output = bytearray()
    index = bytearray(table)
    remaining = set(LINES)
    for off in range(0, len(table) - 8, 8):
        text_id, style, start, end = unpack_from('>HHI4xI', table, off)
        assert start >> 24 == 7 and end >> 24 == 7
        old = bank[start & 0xFFFFFF:end & 0xFFFFFF]
        pack_into('>I', index, off + 4, 0x07000000 | len(output))
        if text_id in LINES:
            terminal = old.rstrip(b'\0')[-2:]
            assert terminal in (b'\x19\xbf', b'\xe0\xbf')
            body = text_body(LINES[text_id], widths)[:-2] + terminal
            voice = b'\x1e\x68\x43' if text_id in (0xD5E, 0xD62, 0xD66, 0xD6E) else b''
            message = b'\x08' + old[1:11] + voice + body
            output.extend(message.ljust((len(message) + 3) & ~3, b'\0'))
            remaining.remove(text_id)
        else:
            output.extend(old)
    assert not remaining and unpack_from('>H', table, len(table) - 8)[0] == 0xFFFF
    pack_into('>I', index, len(table) - 4, 0x07000000 | len(output))
    builder.place(46, index, grow=False, compress=False)
    return output


def branch(data, source, target):
    delta = (target - source - 4) // 4
    assert -32768 <= delta <= 32767 and (target - source) % 4 == 0
    pack_into('>2I', data, source, 0x10000000 | (delta & 0xFFFF), 0)


def pack_poses(frames, mesh):
    rest = frames[8]
    poses = []
    for frame in frames:
        assert len(frame['faces']) == len(rest['faces'])
        pose = {}
        for (mat, corners), (pose_mat, posed) in zip(rest['faces'], frame['faces']):
            assert mat == pose_mat
            for vertex, destination in zip(corners, posed):
                assert vertex[3:] == destination[3:]
                pose[tuple(vertex)] = destination[:3]
        poses.append(pose)

    base_vertices = bytearray()
    deltas = [bytearray() for _ in frames]

    def vertices(batch):
        offset = len(base_vertices)
        for vertex in batch:
            base_vertices.extend(pack('>3hH2h4B', *vertex[:3], 0, *vertex[3:5], *vertex[5:8], 255))
            for changes, pose in zip(deltas, poses):
                changes.extend(pack('>3b', *(round((x-y) / 32) for x, y in zip(pose[tuple(vertex)], vertex))))
        return 0x0C000000 | offset

    dl = model(mesh, rest, {}, segment=0x0B, vertex_pack=vertices)
    base = append(mesh, base_vertices, 16)
    changed = append(mesh, b''.join(deltas), 4)
    return 0x0B000000 | dl, len(base_vertices) // 16, base, changed


def install_model(builder, actor, frames, code, function):
    entry = 0x109B20 + actor * 32
    vstart, vend, base, old_end, _, profile = unpack_from('>6I', builder.code, entry)
    slot = next(i for i, record in enumerate(builder.r.entries) if record[:2] == (vstart, vend))
    overlay = bytearray(builder.r.read(slot))
    draw = unpack_from('>I', overlay, profile - base + 28)[0] - base
    footer_size = unpack_from('>I', overlay, len(overlay) - 4)[0]
    footer = bytearray(overlay[-footer_size:])
    text, data, rodata, bss, count = unpack_from('>5I', footer)
    del overlay[-footer_size:]
    assert len(overlay) == text + data + rodata and bss == 0 and old_end - base == vend - vstart
    for i in range(count):
        relocation = unpack_from('>I', footer, 20 + i * 4)[0]
        assert relocation >> 30 != 1 or (relocation & 0xFFFFFF) not in (draw, draw + 4)
    if actor == 0x23A:
        # Use the stock reveal camera, then close after Taja's one-line prompt.
        assert unpack_from('>I', overlay, 0xDB4)[0] == 0x860C049C
        pack_into('>I', overlay, 0xDB4, 0x860C049E)
        assert unpack_from('>I', overlay, 0x1064)[0] == 0x10410006
        pack_into('>I', overlay, 0x1064, 0x1041000A)
    hook = append(overlay, bytes(32), 16)
    compiled = append(overlay, code, 16)
    info = append(overlay, bytes(20), 4)
    mesh = bytearray()
    if actor == 0x23A:
        dl, count, vertices, poses = pack_poses(frames, mesh)
    else:
        dl = 0x0B000000 | model(mesh, frames[0], {}, segment=0x0B)
        count = vertices = poses = 0
    anchor = append(overlay, mesh, 16)
    pack_into('>5I', overlay, info, anchor - info, dl, count, vertices, poses)
    # BAL makes a position-independent anchor in the relocated vanilla overlay.
    delta = info - (hook + 12)
    assert 0 < delta < 32768
    pack_into('>5I', overlay, hook, 0x03E04025, 0x04110002, 0, 0, 0x27E60000 | delta)
    branch(overlay, hook + 20, compiled + function)
    pack_into('>I', overlay, hook + 24, 0x0100F825)  # Restore the caller's return address.
    branch(overlay, draw, hook)
    overlay.extend(bytes(-len(overlay) % 16))
    pack_into('>I', footer, 8, len(overlay) - text - data)
    overlay.extend(footer)
    new_start, new_end = builder.place(slot, overlay)
    pack_into('>4I', builder.code, entry, new_start, new_end, base, base + len(overlay))
    print(f'Actor {actor:#x}: {len(mesh)} mesh bytes, {len(overlay)} overlay bytes')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'models', 'actors', 'clean', 'prior', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    base = args.base.read_bytes()
    clean = romio.canonical_rom(args.clean.read_bytes())
    prior = args.prior.read_bytes()
    assert sha256(base).hexdigest() == BASE and sha256(clean).hexdigest() == CLEAN
    assert romio.apply_bps(clean, prior) == base
    builder = Builder(base)
    models = json.loads(args.models.read_text())
    assert len(models['oggy']) == 10
    code, symbols = object_text(args.actors)
    install_model(builder, 0x23A, models['oggy'], code, symbols['oggyDraw'])
    install_model(builder, 0xB9, [models['chicken']], code, symbols['chickenDraw'])
    bank = install_dialogue(builder)
    write_core_and_bank(builder, bank)
    romio.repair_checksum(builder.r.data)
    result = bytes(builder.r.data)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'test.z64').write_bytes(result)
    (args.output / 'Oggy-Don-Gero-PAL11.bps').write_bytes(cumulative_patch(clean, prior, base, result))
    print('SHA-256', sha256(result).hexdigest())


if __name__ == '__main__':
    main()
