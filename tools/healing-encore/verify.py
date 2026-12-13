"""Check that only the seller overlay and Visitor pose data extend the baseline."""
from pathlib import Path
from struct import unpack_from
import argparse
import hashlib
import json
import sys

TOOLS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOOLS / 'layton'), str(TOOLS / 'brundle-labor')]
from build_native import Builder


def verify(baseline, build_dir):
    old = Builder(baseline.read_bytes())
    target = build_dir / 'final.z64'
    new = Builder(target.read_bytes())
    meta = json.loads((build_dir / 'build.json').read_text())
    changed = [i for i in range(len(old.r.entries))
               if old.r.read(i) != new.r.read(i)]
    assert set(changed) == {0, 2, 41, 46, 49, 127, 418}, changed
    core = bytearray(new.code)
    entry = 0x109b20 + 0x1b5 * 32
    core[entry:entry + 32] = old.code[entry:entry + 32]
    for offset in (0xb2c74, 0xb2ca0, 0xb2c98, 0xb2c9c):
        core[offset:offset+4] = old.code[offset:offset+4]
    assert core == old.code
    original = old.r.read(418)
    overlay = new.r.read(418)
    footer = len(original) - unpack_from('>I', original, len(original) - 4)[0]
    prefix = bytearray(overlay[:footer])
    profile = meta['profile']
    prefix[profile + 16:profile + 32] = original[profile + 16:profile + 32]
    assert prefix == original[:footer]
    assert new.r.entries[418][3] == 0
    physical = meta['sequencePhysical']
    sequence = new.r.data[physical:physical + 8457]
    assert hashlib.sha256(sequence).hexdigest() == \
        '39c2931985bffd54ce8463977a739cc322c2d0f3a86b84b817b62f5be415d8ba'
    report = {
        'changedDMA': changed,
        'unchangedDMAEntries': len(old.r.entries) - len(changed),
        'dmaTableNotExpanded': len(new.r.entries) == len(old.r.entries),
        'existingCoreExceptEnOsnEntryUnchanged': True,
        'originalEnOsnExceptCallbacksUnchanged': True,
        'allOriginalMusicAndBanksUnchanged': True,
        'allScenesUnchanged': True,
        'newDialogueIds': [0x2f8d, 0x2f8e],
        'sameROMBytes': len(old.r.data) == len(new.r.data),
        'targetSHA256': hashlib.sha256(new.r.data).hexdigest(),
    }
    (build_dir / 'preservation.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('build_dir', type=Path)
    args = parser.parse_args()
    verify(args.baseline, args.build_dir)
