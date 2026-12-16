"""Verify the cumulative PAL BPS and every part of the cartridge outside the brood update."""
import json
import sys
from pathlib import Path
from struct import unpack_from as u

from brood import (ACTOR, BANK_START, BASE, CODE_OFFSET, OLD_INFO_SIZE, ORIGINAL_ROW,
                   PHYSICAL, SLOT, Builder, actor_parts, check_space, romio, sha)
from build import field_headers

CLEAN = 'f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'


def region(row):
    start, end, physical, stored_end = row
    return physical, stored_end or physical+end-start


def compare_cartridges(a, b):
    # The compressed code may change its storage extent. Its decompressed
    # contents are identical apart from the spider's overlay table entry.
    assert a.code[:ACTOR] == b.code[:ACTOR]
    assert a.code[ACTOR+24:] == b.code[ACTOR+24:]
    assert len(a.source) == len(b.source) and len(a.r.entries) == len(b.r.entries)
    assert a.r.entries[49][:2] == b.r.entries[49][:2]
    allowed = [(16,24), region(a.r.entries[49]), region(b.r.entries[49]), region(b.r.entries[SLOT])]
    changed = []
    for i, (orig, updated) in enumerate(zip(a.r.entries,b.r.entries)):
        if i in (49, SLOT):
            pos = romio.DMA_OFFSET + i*16
            allowed.append((pos,pos+16))
            changed.append(i)
        else:
            assert orig == updated, i
            lo, hi = region(orig)
            if a.source[lo:hi] != b.source[lo:hi]:
                assert i in (0,2), i
                changed.append(i)
    cursor = 0
    for lo, hi in sorted(allowed):
        assert a.source[cursor:lo] == b.source[cursor:lo]
        cursor = max(cursor,hi)
    assert a.source[cursor:] == b.source[cursor:]
    assert a.r.read(8) == b.r.read(8)
    room = b.r.read(1332)
    lists = 0
    for _, op, n, ptr in field_headers(room,3):
        if op == 1:
            assert sum(u('>H',room,(ptr&0xffffff)+j*16)[0] == 0x56 for j in range(n)) == 1
            lists += 1
    assert lists == 10
    return dict(changedDMA=changed, dmaCount=len(b.r.entries), allOtherCartridgeBytesIdentical=True,
                fieldListsUnchanged=lists, giantModelAndWalkUnchanged=True)


def check_actor(a, b, meta):
    old_profile, old_data = actor_parts(a,8)
    profile, data = actor_parts(b,SLOT)
    assert profile[:12]+profile[16:] == old_profile[:12]+old_profile[16:]
    assert u('>I',profile,12)[0] == meta['instanceBytes']
    assert data[:OLD_INFO_SIZE] == old_data[:OLD_INFO_SIZE]
    payload = b.r.read(SLOT)
    old = a.r.read(SLOT)
    check_space(a,len(payload))
    assert payload[:len(old)] == old
    start, end, physical, flags = b.r.entries[SLOT]
    assert (start,physical,flags) == (ORIGINAL_ROW[0],PHYSICAL,0)
    addr, count, *rest = u('>8I',data,OLD_INFO_SIZE)
    overlay, limit = u('>II',b.code,ACTOR)
    assert addr == ORIGINAL_ROW[1] and addr+count == overlay and limit == end
    assert overlay == meta['overlayVrom'] and limit-overlay == meta['overlayBytes']
    pool = u('>I',data,12)[0]
    assert BANK_START+count <= pool
    bank = payload[len(old):len(old)+count]
    brood = meta['brood']
    assert count == brood['bankBytes'] and brood['codeOffset'] == CODE_OFFSET
    assert rest == brood['displayOffsets']+[brood['updateEntry'],brood['drawEntry']]
    assert all(0 <= at < brood['meshBytes'] and not at%8 for at in rest[:4])
    assert all(CODE_OFFSET <= pc < CODE_OFFSET+brood['codeBytes'] and not pc%4 for pc in rest[4:])
    assert sha(bank[:brood['meshBytes']]) == brood['meshSHA256'] == brood['model']['sha256']
    assert sha(bank[CODE_OFFSET:CODE_OFFSET+brood['codeBytes']]) == brood['codeSHA256']
    return dict(overlaySlot=SLOT, originalPrefixByteExact=True, oldPhysicalBytesPreserved=True,
                broodBankByteExact=True, posePoolBytes=pool, broodBankEnd=BANK_START+count,
                posePoolHeadroom=pool-BANK_START-count, actorInstanceBytes=meta['instanceBytes'])


def check_music(a,b,meta):
    digests = []
    for k in ('music','victory'):
        info = meta[k]
        v, n = info['sequencePhysical'], info['sequenceBytes']
        assert a.source[v:v+n] == b.source[v:v+n]
    off,n = u('>II',b.code,0x132a40+11*16)
    off += b.r.entries[3][2]
    font = b.source[off:off+n]
    assert a.source[off:off+n] == font
    for num in range(10,14):
        ins = u('>I',font,8+4*num)[0]
        sample = u('>I',font,ins+16)[0]
        bits,addr,lo,_ = u('>4I',font,sample)
        size = bits & 0xffffff
        assert bits>>24 == 8 and size
        assert u('>I',font,lo+8)[0] == (0xffffffff if num<12 else 0)
        assert a.source[addr:addr+size] == b.source[addr:addr+size]
        digests.append(sha(b.source[addr:addr+size]))
    return dict(bossV9SequenceUnchanged=True, bossV9ChannelSHA256=digests[:2],
                victoryV4SequenceUnchanged=True, victoryV4ChannelSHA256=digests[2:], victoryLoopCount=0)


def verify(clean, base, folder, patch):
    meta = json.loads((folder/'build.json').read_text())
    a, b = Builder(base.read_bytes()), Builder((folder/'final.z64').read_bytes())
    original, bps = clean.read_bytes(), patch.read_bytes()
    assert sha(original) == CLEAN and sha(a.source) == meta['baseSHA256'] == BASE
    assert sha(b.source) == meta['targetSHA256']
    assert romio.apply_bps(original,bps) == b.source
    assert u('>II',b.source,16) == romio.cic6105(b.source)
    result = dict(cleanSHA256=CLEAN, previousSHA256=BASE, targetSHA256=meta['targetSHA256'],
                  patchSHA256=sha(bps), bytes=len(bps), cleanROMRoundTripExact=True, cic6105Verified=True)
    result.update(compare_cartridges(a,b))
    result.update(check_actor(a,b,meta))
    result.update(check_music(a,b,meta))
    (folder/'preservation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    verify(*map(Path,sys.argv[1:]))
