"""Reapply both cumulative patches and check all untouched cartridge bytes."""
import json
from pathlib import Path
from struct import unpack_from
import sys
from install import (Builder, BASE, SLOT, SCENE, ACTOR_ENTRY, ENTRY, LABEL, SOUTH,
                     TABLE, CODE_VRAM, EYES, romio, sha)
from build_native import get_command
from helpers import polygon_floor

CLEAN='f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'


def end(row):
    a,z,p,q=row
    return q or p+z-a


def verify(clean,base,folder,preview):
    t=Builder((folder/'final.z64').read_bytes())
    meta=json.loads((folder/'build.json').read_text())
    patch=(folder/'patch.bps').read_bytes()
    assert meta['targetSHA256']==sha(t.source) and meta['previewSouthGate']==preview
    assert len(base.source)==len(t.source) and romio.apply_bps(clean,patch)==t.source
    assert romio.cic6105(t.source)==unpack_from('>2I',t.source,16)
    assert len(t.r.entries)==len(base.r.entries)==1588
    original=base.r.entries[SLOT]
    current=t.r.entries[SLOT]
    assert original[0]==current[0] and original[2:]==current[2:]
    assert t.r.entries[49][:2]==base.r.entries[49][:2]
    allowed=[(16,24),(end(original),end(current))]
    for b in (base,t):
        row=b.r.entries[49]
        allowed.append((row[2],end(row)))
    for i in [SLOT,49]:
        at=romio.DMA_OFFSET+16*i
        allowed.append((at,at+16))
    cursor=0
    for a,z in sorted(allowed):
        assert base.source[cursor:a]==t.source[cursor:a]
        cursor=max(z,cursor)
    assert base.source[cursor:]==t.source[cursor:]
    changed=[]
    for i,(before,after) in enumerate(zip(base.r.entries,t.r.entries)):
        if i not in (SLOT,49):
            assert before==after
        if before!=after or base.source[before[2]:end(before)]!=t.source[after[2]:end(after)]:
            changed.append(i)
    assert set(changed)<=set([0,2,SLOT,49])
    assert t.r.read(SLOT).startswith(base.r.read(SLOT))
    extra=t.source[end(original):end(current)]
    assert sha(extra)==meta['contentSHA256']
    # Audit the decompressed code independently of physical Yaz0 placement.
    code=bytearray(t.code)
    slots=[(TABLE+16*SCENE,8),(ENTRY,8),(LABEL,8),(ACTOR_ENTRY,24)]
    if preview:
        slots.append((SOUTH,4))
    for pos,n in slots:
        code[pos:pos+n]=base.code[pos:pos+n]
    assert code==base.code
    assert unpack_from('>IBBH',t.code,LABEL)==(CODE_VRAM+LABEL+4,SCENE,0,0x102)
    assert unpack_from('>II',t.code,ENTRY)==(0x1000000,CODE_VRAM+LABEL)
    assert t.code[SOUTH:SOUTH+4].hex()==('06000102' if preview else '2d064102')
    scene_start,scene_end=unpack_from('>2I',t.code,TABLE+16*SCENE)
    scene=extra[scene_start-original[1]:scene_end-original[1]]
    assert list(unpack_from('>2I',scene,get_command(scene,0,4)[2]))==meta['roomRange']
    assert scene_start==meta['roomRange'][1] and original[1]==meta['roomRange'][0]
    assert unpack_from('>2I',t.code,ACTOR_ENTRY)==(scene_end,current[1])
    assert unpack_from('>H',scene,get_command(scene,0,0x13)[2])[0]==0xd810
    floor=polygon_floor(scene)
    assert all(floor(x,0,z)==0 for z in range(-6300,3781,30) for x in (-150,0,150))
    # Native maximum drift by axis is 18, 40 and 14 units. Test a bounding
    # sphere of 47 around each rest position against all other eyes.
    for i,(x,y,z,r,c) in enumerate(EYES):
        assert y-r-40>150
        for a,b,d,r2,_ in EYES[:i]:
            assert (x-a)**2+(y-b)**2+(z-d)**2>(r+r2+94)**2
    assert t.r.read(1565)==base.r.read(1565) and t.r.read(1332)==base.r.read(1332)
    result=dict(cleanSHA256=CLEAN,baseSHA256=BASE,targetSHA256=sha(t.source),
                patchSHA256=sha(patch),bytes=len(patch),cleanROMRoundTripExact=True,
                cic6105Verified=True,changedDMA=changed,dmaCount=len(base.r.entries),
                allOtherCartridgeBytesIdentical=True,oldDMAPrefixIdentical=True,
                originalAudioAndBossDataUnchanged=True,previewSouthGate=preview,
                scenePayloadSHA256=sha(extra),floorSamples=3*len(range(-6300,3781,30)))
    (folder/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
    return t


def main(clean,previous,prod,test):
    clean=clean.read_bytes()
    base=Builder(previous.read_bytes())
    assert sha(clean)==CLEAN and sha(base.source)==BASE
    normal=verify(clean,base,prod,False)
    gate=verify(clean,base,test,True)
    assert gate.r.read(SLOT)==normal.r.read(SLOT)
    assert gate.code[:SOUTH]==normal.code[:SOUTH] and gate.code[SOUTH+4:]==normal.code[SOUTH+4:]


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
