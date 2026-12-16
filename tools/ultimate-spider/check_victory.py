"""Verify every unrelated byte, the active audio data and the cumulative BPS."""
from pathlib import Path
from struct import unpack_from as u
import hashlib,json,sys
T=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(T/'brundle-labor'))
from build_native import Builder,romio
from build import field_headers

def sha(buf):
    return hashlib.sha256(buf).hexdigest()

clean,base,folder,patch=map(Path,sys.argv[1:])
meta=json.loads((folder/'build.json').read_text())
a=Builder(base.read_bytes());b=Builder((folder/'final.z64').read_bytes())
assert sha(a.source)==meta['baseSHA256'] and sha(b.source)==meta['targetSHA256']
assert romio.apply_bps(clean.read_bytes(),patch.read_bytes())==b.source
assert u('>II',b.source,16)==romio.cic6105(b.source)
actor=0x109b20+0x56*32
font=0x132a40+11*16
assert len(a.code)==len(b.code)
for i,(x,y) in enumerate(zip(a.code,b.code)):
    assert x==y or actor<=i<actor+32 or font<=i<font+16,hex(i)
assert len(a.r.entries)==len(b.r.entries)
changed=[i for i in range(len(b.r.entries)) if a.r.read(i)!=b.r.read(i)]
assert set(changed)<={0,2,8,49}
v,z,phy,q=b.r.entries[8]
assert (v,phy,q)==(a.r.entries[8][0],a.r.entries[8][2],0)
start=u('>I',a.code,actor)[0]
assert u('>II',b.code,actor)==(start,z)
assert a.r.read(8)[:start-v]==b.r.read(8)[:start-v]
def data(builder):
    overlay=builder.r.read(8)[start-v:]
    pos=16+u('>h',overlay,18)[0]
    return overlay[pos:pos+148]
assert data(a)==data(b)
v9,sz=u('>II',data(b),60)
assert a.source[v9:v9+sz]==b.source[v9:v9+sz]
def bank(builder):
    p,n=u('>II',builder.code,font)
    p+=builder.r.entries[3][2]
    return builder.source[p:p+n]
x,y=bank(a),bank(b)
assert x[:56]==y[:56] and x[64:]==y[64:len(x)]
digests=[]
for num in range(10,14):
    ins=u('>I',y,8+4*num)[0]
    sample=u('>I',y,ins+16)[0]
    bits,addr,lo,book=u('>4I',y,sample)
    size=bits&0xffffff
    count=u('>I',y,lo+8)[0]
    assert bits>>24==8 and count==(0xffffffff if num<12 else 0)
    if num<12:
        assert a.source[addr:addr+size]==b.source[addr:addr+size]
        digests.append(sha(b.source[addr:addr+size]))
    else:assert size==81000
lists=0
room=b.r.read(1332)
for off,op,n,ptr in field_headers(room,3):
    if op==1:
        assert sum(u('>H',room,(ptr&0xffffff)+j*16)[0]==0x56 for j in range(n))==1
        lists+=1
assert lists==10
# Check the entire cartridge including areas omitted from DMA indexing.
music=meta['victory']
allowed=[(16,24),(romio.DMA_OFFSET+8*16,romio.DMA_OFFSET+9*16),
         (romio.DMA_OFFSET+49*16,romio.DMA_OFFSET+50*16),
         (phy+start-v,phy+z-v),(music['payloadPhysical'],music['payloadPhysical']+music['payloadBytes'])]
allowed.extend(t.r.entries[49][2:4] for t in (a,b))
cursor=0
for lo,hi in sorted(allowed):
    assert a.source[cursor:lo]==b.source[cursor:lo]
    cursor=max(cursor,hi)
assert a.source[cursor:]==b.source[cursor:] and len(a.source)==len(b.source)
report={'cleanSHA256':sha(clean.read_bytes()),'previousSHA256':sha(a.source),'targetSHA256':sha(b.source),
        'patchSHA256':sha(patch.read_bytes()),'bytes':patch.stat().st_size,
        'cleanROMRoundTripExact':True,'cic6105Verified':True,'dmaCount':len(b.r.entries),
        'changedDMA':changed,'allOtherCartridgeBytesIdentical':True,'fieldListsUnchanged':lists,
        'bossV9SequenceUnchanged':True,'bossV9ChannelSHA256':digests,'victoryLoopCount':0}
(folder/'preservation.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
