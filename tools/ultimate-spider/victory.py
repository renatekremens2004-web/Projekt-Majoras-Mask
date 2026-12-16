"""Install the PAL11 victory update on the exact cumulative V9 build."""
import hashlib, json, subprocess, sys
from pathlib import Path
from struct import pack, pack_into, unpack_from as u
HERE=Path(__file__).resolve().parent
T=HERE.parent
sys.path[:0]=[str(T/'brundle-labor'),str(T/'doctor')]
from build_native import Builder, append, romio
from build import object_text
from stream import encode_channels

def sha(buf):
    return hashlib.sha256(buf).hexdigest()

def audio(b,wav,out,start):
    length,enc=encode_channels(wav,out)
    assert length==144000
    e=0x132a40+11*16
    off,n=u('>2I',b.code,e)
    ab=b.r.entries[3][2]
    old=bytes(b.r.data[ab+off:ab+off+n])
    # V9 has exactly two unused pointer words after program 11, before
    # the first sample. All existing offsets and sample data stay intact.
    assert n==4432 and b.code[e+12]==12 and old[56:64]==bytes(8)
    font=bytearray(old)
    payload=bytearray()
    for ch,(raw,book,_) in enumerate(enc):
        sample=start+append(payload,raw,16)
        bo=append(font,book,16)
        lo=append(font,pack('>4I',0,length,0,length),16)
        so=append(font,pack('>4I',0x08000000|len(raw),sample,lo,bo),16)
        env=append(font,pack('>6h',1,32700,1000,32700,-1,0),4)
        ins=append(font,pack('>4BIIfIfIf',0,0,127,0xf5,env,0,0,so,1.,0,0),16)
        pack_into('>I',font,56+ch*4,ins)
    assert font[:56]==old[:56] and font[64:n]==old[64:]
    fs=append(payload,font,16)
    pack_into('>2I',b.code,e,start+fs-ab,len(font))
    b.code[e+12]=14
    mus=(T/'patrick/stream.mus').read_text()
    mus=mus.replace('instr 16','instr 12').replace('instr 17','instr 13').replace('cvol 127','cvol 108')
    mus=mus.replace('    jump start','')
    (out/'victory.mus').write_text(mus)
    seq=out/'victory.aseq'
    subprocess.run(['/tmp/layton/seq64/seq64_console','--in='+str(out/'victory.mus'),'--out='+str(seq),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=subprocess.DEVNULL)
    block=seq.read_bytes()
    sq=append(payload,block,16)
    assert len(block)>32 and not any(b.r.data[start:start+len(payload)])
    b.r.data[start:start+len(payload)]=payload
    return {'sequencePhysical':start+sq,'sequenceBytes':len(block),'payloadPhysical':start,'payloadBytes':len(payload),'programs':[12,13],'frames':length,'loopCount':0,'sampleRate':32000,'seconds':length/32000,'wavSHA256':sha(wav.read_bytes())}

def compile_text(source,out,defines=()):
    obj=out/(source+'.o')
    subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1',*defines,'-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-Os','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(HERE/(source+'.c'))],check=True)
    return object_text(obj)

def overlay(info,profile,out,defines=()):
    code,symbol=compile_text('runtime',out,defines)
    data=bytearray(160)+code
    ts=append(data,profile,16)
    infoOffset=append(data,info,16)
    for j,name in enumerate(('init','destroy','update','draw')):
        origin=j*40
        delta=infoOffset-origin-16
        assert 0<delta<32768
        target=160+symbol[name]
        pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|delta,0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
    data.extend(bytes(-len(data)%16))
    data+=pack('>12I',ts,len(data)-ts,0,0,4,*[0x82000000|j for j in (16,20,24,28)],0,0,48)
    return data,ts

def main(src,wav,out):
    out.mkdir(parents=True,exist_ok=True)
    b=Builder(src.read_bytes())
    meta=json.loads((T.parent/'media/Spielstand-Aktuell/Pruefung/Termina-Spinne-Build.json').read_text())
    assert sha(b.source)==meta['targetSHA256']=='3b97593184ae2c2b901b0edb348056bfa97d8c69c2d9f5c9821df1221283fee2'
    a,z,phy,q=b.r.entries[8]
    entry=0x109b20+0x56*32
    v,end,base,_,_,prof=u('>6I',b.code,entry)
    assert end==z and q==0 and base==0x80e10000
    old=b.r.read(8)[v-a:]
    i=16+u('>h',old,18)[0]
    # The sample reader uses cartridge addresses like the existing private
    # streams. Reserve 4 KiB beyond the DMA tail for overlay growth.
    music=audio(b,wav,out/'audio',phy+z-a+4096)
    info=old[i:i+148]+pack('>II',music['sequencePhysical'],music['sequenceBytes'])
    data,profile=overlay(info,old[prof-base:prof-base+32],out)
    newend=v+len(data)
    assert newend<=min(x[0]for x in b.r.entries if x[0]>=end)
    assert 0<=newend-end<=4096 and not any(b.r.data[phy+end-a:phy+newend-a])
    b.r.data[phy+v-a:phy+newend-a]=data
    b.entry(8,(a,newend,phy,0))
    pack_into('>6I',b.code,entry,v,newend,base,base+len(data),0,base+profile)
    b.place(49,b.code,grow=False)
    romio.repair_checksum(b.r.data)
    (out/'final.z64').write_bytes(b.r.data)
    meta.update(baseSHA256=sha(b.source),targetSHA256=sha(b.r.data),overlayBytes=len(data),victory=music,
                musicRevision=9,lastModelExclusive=61,freeAt=64,jingleAt=23,firstFlameAt=22,rewardVisibleAfter=73,claimAt=104,jingleRevision=4)
    (out/'build.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta['targetSHA256'],len(data),music)

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
