"""Reapply both cumulative patches and audit the delta against 79a8eef."""
from pathlib import Path
from struct import unpack_from as u
import json
import sys
from encounter import BASE, PAL, sha, Builder, SLOT, SCENE, ACTOR_ENTRY, TABLE, SOUTH, romio
from verify import end, polygon_floor


def check_cast(base,actor):
    # Recover the private cast bank via the PC-relative init stub.
    bank=16+u('>H',actor,18)[0]
    assert u('>I',actor,bank+8)[0]==30
    cast=actor[bank+384:]
    for row,num in [(0,0xe2),(3,0x14c),(5,0x154),(6,0x14d)]:
        obj=u('>I',cast,32+row*32+4)[0]
        vr=u('>II',base.code,0x11d420+8*num)
        slot=next(j for j,e in enumerate(base.r.entries)if e[:2]==vr)
        assert cast[obj:obj+vr[1]-vr[0]]==base.r.read(slot)
    index,stream=u('>II',cast,24)
    count,last=u('>HH',cast,index)
    assert 241<=count<=512 and last==72
    assert max(cast[index+4:index+4+count])<241
    import numpy as np
    pos=np.frombuffer(cast,dtype='>i2',offset=stream,count=73*241*4)
    xyz=pos.reshape(73,241,4)[:,:,:3].astype(float)/16
    assert len(np.unique(xyz.reshape(73,-1),axis=0))==73
    # Distances between finger tips are invariant under a rigid transform.
    # Check that they open and close independently of the flight path.
    spread=np.linalg.norm(xyz[:,12]-xyz[:,132],axis=1)
    assert spread[29]>spread[36]+30
    assert xyz[48,:,1].min()>=1 and xyz[48,:,1].max()<50
    return dict(poses=len(xyz),vertices=241,cacheVertices=count,
                openTipSpan=round(float(spread[29]),2),
                closedTipSpan=round(float(spread[36]),2),
                matchedProjectObjects=['Ran','Mr. Incredible','Knofensa','Thaddäus'])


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
    rig=check_cast(base,extra[limit-scene:])
    result=dict(glove=rig,cleanSHA256=PAL,baseSHA256=BASE,targetSHA256=sha(t.source),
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
