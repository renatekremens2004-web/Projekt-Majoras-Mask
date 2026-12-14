"""Verify cumulative assets and every relocated shared-container actor."""
from pathlib import Path
from struct import unpack_from as u
import sys, json, hashlib
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/p) for p in ('pikmin','layton','brundle-labor','doctor')]
from build_native import Builder,get_command,headers

base,target,out=map(Path,sys.argv[1:])
a,b=Builder(base.read_bytes()),Builder(target.read_bytes())
changed=[];unchanged=0
assert len(a.r.entries)==len(b.r.entries)
for n in range(len(a.r.entries)):
    ea,eb=a.r.entries[n],b.r.entries[n]
    if ea[2] in (0,0xffffffff):continue
    if bytes(a.r.read(n))!=bytes(b.r.read(n)):changed.append(n)
    else:unchanged+=1
assert set(changed)<={2,8,41,46,49,1158,1161,1379,1382},changed
assert b.r.read(8)[:len(a.r.read(8))]==a.r.read(8)
relocated=[]
for n in range(0x2b2):
    offset=0x109b20+n*32
    av=a.code[offset:offset+32];bv=b.code[offset:offset+32]
    if n==0x53:continue
    start,end=u('>2I',av)
    if a.r.entries[8][0]<=start<end<=a.r.entries[8][1]:
        left,right=u('>2I',bv)
        assert left-b.r.entries[8][0]==start-a.r.entries[8][0]
        assert right-left==end-start and av[8:]==bv[8:]
        relocated.append(n)
    else: assert av==bv,hex(n)

def messages(rom):
    bank,table=rom.r.read(41),rom.r.read(46);result={}
    for at in range(0,len(table)-8,8):
        tid,kind,start,end=u('>HHI4xI',table,at)
        if tid==0xffff:break
        result[tid]=(kind,bytes(bank[start&0xffffff:end&0xffffff]))
    return result
ma,mb=messages(a),messages(b)
for key,val in ma.items():assert mb[key]==val,hex(key)
assert len(mb)==len(ma)+1
added=set(mb)-set(ma)
assert added=={0x2f9e}
# Old room bytes are untouched apart from actor-list commands; the appended list
# contains all original actors byte-for-byte, followed by the new NPC.
for room in (1161,1382):
    ra,rb=a.r.read(room),b.r.read(room)
    expected=bytearray(ra)
    for at,op,n,ptr in headers(ra,3):
        if op!=1:continue
        _,newn,newp=u('>BB2xI',rb,at)
        assert newn==n+1
        oldp=ptr&0xffffff;newp&=0xffffff
        assert rb[newp:newp+n*16]==ra[oldp:oldp+n*16]
        assert u('>H',rb,newp+n*16)[0]==0x53
        expected[at:at+8]=rb[at:at+8]
    assert rb[:len(ra)]==expected
report={'sourceSHA256':hashlib.sha256(base.read_bytes()).hexdigest(),
        'targetSHA256':hashlib.sha256(target.read_bytes()).hexdigest(),
        'unchangedDMAFiles':unchanged,'changedDMAFiles':changed,
        'allExistingNPCProfilesRetained':True,'relocatedContainerActors':relocated,
        'allExistingSharedOverlaysByteExact':True,'allOldMessagesByteExact':True,
        'newMessageIDs':[f'0x{k:04X}' for k in added],
        'allMusicAndOtherScenesByteExact':True,'originalSwampActorsByteExact':True}
out.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
