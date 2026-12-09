"""Extract only Kogoro's original mesh/atlas from the supplied PS2 ISO."""
from pathlib import Path
from struct import unpack_from
import argparse
import hashlib

EXPECTED = {
    'npc102_std.upl': (377717, 'e8ce8f2a7a51d1554104022520344ba27055315574e5ab8bc67066c0421d646f'),
    '102_t01.tm2': (132160, '38c676d36947c1ab886b189df87d04ca3eb4653409abe2c336f45c399d8b2465'),
}


def extract(iso, output):
    with iso.open('rb') as stream:
        stream.seek(16 * 2048)
        volume = stream.read(2048)
        assert volume[:7] == b'\x01CD001\x01', 'Expected ISO9660 PS2 image'
        files = {}

        def directory(sector, size, prefix=''):
            stream.seek(sector * 2048)
            data = stream.read(size)
            at = 0
            while at < len(data):
                length = data[at]
                if not length:
                    at = (at // 2048 + 1) * 2048
                    continue
                record = data[at:at + length]
                at += length
                name = record[33:33 + record[32]].decode('ascii').split(';')[0]
                if name in ('\0', '\1'):
                    continue
                extent, size = unpack_from('<I4xI', record, 2)
                path = prefix + name
                if record[25] & 2:
                    directory(extent, size, path + '/')
                else:
                    files[path] = (extent * 2048, size)

        root = volume[156:190]
        directory(unpack_from('<I', root, 2)[0], unpack_from('<I', root, 10)[0])
        hed_at, hed_size = files['DATA/DMAP.HED']
        dat_at, dat_size = files['DATA/DMAP.DAT']
        stream.seek(hed_at)
        index = stream.read(hed_size)
        candidates = {name: [] for name in EXPECTED}
        for at in range(0, len(index) - 43, 44):
            name = index[at + 8:at + 40].split(b'\0')[0].decode('ascii',errors='replace')
            if name in candidates:
                offset, size = unpack_from('<2I', index, at)
                assert offset + size <= dat_size
                candidates[name].append((offset, size))
        output.mkdir(parents=True, exist_ok=True)
        for name, (size, checksum) in EXPECTED.items():
            for offset, length in reversed(candidates[name]):
                if length != size:
                    continue
                stream.seek(dat_at + offset)
                data = stream.read(size)
                if hashlib.sha256(data).hexdigest() == checksum:
                    (output / name).write_bytes(data)
                    print(name, size, checksum)
                    break
            else:
                raise ValueError(f'Original asset not found: {name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('iso', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    extract(args.iso, args.output)
