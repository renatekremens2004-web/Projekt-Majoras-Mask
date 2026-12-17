"""Reapply both cumulative patches and audit the delta against 79a8eef."""
from pathlib import Path
from struct import unpack_from as u
import json
import sys
from encounter import BASE, PAL, sha, Builder, SLOT, SCENE, ACTOR_ENTRY, TABLE, SOUTH, romio
from verify import end, polygon_floor


def verify(clean,base,folder,preview):
    t=Builder((folder/'final.z64').read_bytes())
    meta=json.loads((folder/'build.json').read_text())
    patch=(folder/'patch.bps').read_bytes()
    assert meta['targetSHA256']==sha(t.source) and meta['previewSouthGate']==preview
    assert len(base.source)==len(t.source) and romio.apply_bps(clean,patch)==t.source
    assert romio.cic6105(t.source)==u('>2I',t.source,16)
    assert len(t.r.entries)==len(base.r.entries)==1588
    changed=[]
    for i,(before,after) in enumerate(zip(base.r.entries,t.r.entries)):
        if before!=after or base.source[before[2]:end(before)]!=t.source[after[2]:end(after)]:
            changed.append(i)
    assert set(changed)<=set([0,2,SLOT,41,46,49])
    pre=base.r.entries[SLOT]
    cur=t.r.entries[SLOT]
    assert pre[0]==cur[0] and pre[2:]==cur[2:]
    scene,limit=u('>II',t.code,TABLE+SCENE*16)
    assert u('>II',t.code,ACTOR_ENTRY)==(limit,cur[1])
    raw=t.r.read(SLOT)
    assert raw[:scene-cur[0]]==base.r.read(SLOT)[:scene-cur[0]]
    extra=raw[scene-cur[0]:]
    assert sha(extra)==meta['scenePayloadSHA256']
    room=extra[:limit-scene]
    previous=base.r.read(SLOT)[scene-cur[0]:limit-cur[0]]
    # Exactly one changed byte in the exit surface, and no change to the floor.
    assert sum(a!=b for a,b in zip(previous,room))==1
    floor=polygon_floor(room)
    assert all(floor(x,0,z)==0 for z in range(-6300,3781,30) for x in (-150,0,150))
    oldbank=base.r.read(41)
    assert t.r.read(41).startswith(oldbank[:-12]) and t.r.read(41).endswith(oldbank[-12:])
    assert t.r.read(46).startswith(base.r.read(46)[:-16])
    assert u('>H',t.r.read(46),len(t.r.read(46))-24)[0]==0x2fa4
    code=bytearray(t.code)
    font=0x132a40+16*26
    ab=t.r.entries[3][2]
    off,n=u('>2I',base.code,font)
    new,size=u('>2I',code,font)
    new+=ab
    old=t.source[ab+off:ab+off+n]
    assert t.source[new:new+24]==old[:24] and t.source[new+32:new+n]==old[32:]
    assert code[font+12]==6
    edits=[(ACTOR_ENTRY,24),(0xb2c9e,2),(font,8),(font+12,1)]
    if preview:edits.append((SOUTH,4))
    for pos,n in edits:code[pos:pos+n]=base.code[pos:pos+n]
    assert code==base.code
    assert t.code[SOUTH:SOUTH+4].hex()==('06000102' if preview else '2d064102')
    # No writes to the other mods, the old object data or the audio banks.
    music,size=meta['seq']
    allowed=[(16,24),(0x6000000,(music+size+15)&~15),(cur[2]+scene-cur[0],end(cur))]
    for slot in (41,46,49,SLOT):
        at=romio.DMA_OFFSET+16*slot
        allowed.append((at,at+16))
        if slot!=SLOT:
            for b in (base,t):
                row=b.r.entries[slot]
                allowed.append((row[2],end(row)))
    cursor=0
    for a,z in sorted(allowed):
        assert base.source[cursor:a]==t.source[cursor:a],(hex(cursor),hex(a))
        cursor=max(z,cursor)
    assert base.source[cursor:]==t.source[cursor:]
    result=dict(cleanSHA256=PAL,baseSHA256=BASE,targetSHA256=sha(t.source),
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
    assert sha(clean)==PAL and sha(base.source)==BASE
    normal=verify(clean,base,prod,False)
    gate=verify(clean,base,test,True)
    assert gate.r.read(SLOT)==normal.r.read(SLOT)
    assert gate.code[:SOUTH]==normal.code[:SOUTH] and gate.code[SOUTH+4:]==normal.code[SOUTH+4:]


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
