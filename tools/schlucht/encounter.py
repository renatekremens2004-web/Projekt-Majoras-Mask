"""Install the encounter over the 79a8eef cumulative target. Private inputs only."""
from pathlib import Path
from struct import unpack_from as u, pack, pack_into
import sys
import json
from install import (Builder, TABLE, SCENE, ACTOR_ENTRY, BASE_VRAM, SLOT, SOUTH,
                     make_overlay, romio, sha)
import figures, place

BASE='a6075dba1286f4f50e290acd4727c80289e24a7d35ab6e13146e5f51dc27efdd'
PAL='f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'

def dialogue(b):
    # German PAL text table, immediately before FFFC. Preserve the sentinel.
    idx=bytearray(b.r.read(46))
    text=bytearray(b.r.read(41))
    end=len(text)-12
    assert u('>HHI',idx,len(idx)-16)==(0xfffc,0,0x07000000+end)
    body=(b'Taya\x11...Bleib stehen.\x11Siehst du die vier da?\x10'
          b'Ich hab eben deinen Namen\x11gefl\xacstert. Ganz leise.\x10'
          b'Alle vier haben mir\x11geantwortet.\x10'
          b'...Mit meiner Stimme.\x10'
          b'Link...\x11Ich kann meine Fl\xacgel nicht\x11mehr bewegen.\x10'
          b'\x17\x01LINK, LAUF!\x00\x18\xbf')
    raw=bytes.fromhex('0000feffffffffffffffff')+body
    raw+=bytes(-len(raw)%4)
    text[end:end]=raw
    idx[-16:]=pack('>HHIHHIHHI',0x2fa4,0,0x07000000+end,0xfffc,0,0x07000000+end+len(raw),0xffff,0,0x07000000+len(text))
    before=b.r.entries[46][1]
    for slot,raw in ((41,text),(46,idx)):
        lo,hi,phys,comp=b.r.entries[slot]
        assert not comp and lo+len(raw)<=min(v for v,*_ in b.r.entries if v>=hi)
        assert not any(b.source[phys+hi-lo:phys+len(raw)])
        b.r.data[phys:phys+len(raw)]=raw
        b.entry(slot,(lo,lo+len(raw),phys,0))
    after=b.r.entries[46][1]
    assert (after+32768)>>16==(before+32768)>>16
    assert u('>I',b.code,0xb2c9c)[0]==0x25ce0000|(before&65535)
    pack_into('>H',b.code,0xb2c9e,after&65535)

def build(source,clean,eye,glove,wav,out,preview):
    out.mkdir(exist_ok=True,parents=True)
    b=Builder(source.read_bytes())
    pal=Builder(clean.read_bytes())
    assert sha(b.source)==BASE and sha(pal.source)==PAL
    dialogue(b)
    seq=place.soundtrack(b,wav,out)
    cast=figures.make(pal,b,glove,seq)
    actor,ts,info=make_overlay(eye,out,cast)
    code=b.code
    start,end,phys,flag=b.r.entries[SLOT]
    v,w=u('>II',code,ACTOR_ENTRY)
    scene,limit=u('>II',code,TABLE+SCENE*16)
    assert w==end and not flag and v==limit
    assert v+len(actor)<=min(x for x,*_ in b.r.entries if x>=end)
    tail=phys+v-start
    assert tail+len(actor)<=min(p for _,_,p,_ in b.r.entries if p>phys)
    assert not any(b.source[phys+end-start:tail+len(actor)])
    # Keep both edge polygons walkable. Only the hand returns Link to town.
    raw=b.r.data
    at=phys+scene-start
    header=u('>I',raw,at+20)[0]&0xffffff
    surface=u('>I',raw,at+header+28)[0]&0xffffff
    assert u('>I',raw,at+surface+8)[0]==0x100
    pack_into('>I',raw,at+surface+8,0)
    raw[tail:tail+len(actor)]=actor
    b.entry(SLOT,(start,v+len(actor),phys,0))
    pack_into('>6I',code,ACTOR_ENTRY,v,v+len(actor),BASE_VRAM,
              BASE_VRAM+len(actor),0,BASE_VRAM+ts)
    if preview:
        assert code[SOUTH:SOUTH+4].hex()=='2d064102'
        pack_into('>BBH',code,SOUTH,SCENE,0,0x0102)
    b.place(49,code,grow=False)
    romio.repair_checksum(raw)
    (out/'final.z64').write_bytes(raw)
    info.update(baseSHA256=BASE,targetSHA256=sha(raw),sceneId=SCENE,entrance=0x1a00,
                previewSouthGate=preview,scenePayloadSHA256=sha(raw[at:tail+len(actor)]),
                figures=9,gloveTriangles=474,gloveFrames=73,gloveJoints=22,impactUpdate=48,seq=seq,text=0x2fa4)
    (out/'build.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)

if __name__=='__main__':
    build(*map(Path,sys.argv[1:7]),'--preview' in sys.argv)
