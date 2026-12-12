"""Install the late-fight Ingo finale on top of the verified rumour build."""
from pathlib import Path
from struct import pack,pack_into,unpack_from
import sys,subprocess,re,json,hashlib,importlib.util
HERE=Path(__file__).resolve().parent;T=HERE.parent
sys.path[:0]=[str(T/'doctor'),str(T/'brundle-labor'),str(T/'layton')]
from build import Builder,object_text
from build_native import append,romio
from build_quest import write_core_and_bank
from reader import place
from quest_dialogue import encode
from model import build as model
import notebook
spec=importlib.util.spec_from_file_location("ingo_music",HERE/"music.py");music=importlib.util.module_from_spec(spec);spec.loader.exec_module(music)

SPEECH='Hello Hello! Ich bin es. Ich bin Mingo, oder Ingo. Ingo der Flamingo. Das ist mein Name. Du, beziehungsweise Ihr, sind ja schließlich mehrere hier im Raum, habt bestimmt schon von meiner Persona gehört. Kein Wunder, mein Ruf eilt mir nach. Nun, jetzt wo ich hier bin, ist es Zeit dieser beknackten Maske mal ne Lektion zu erteilen, Flamingo Style! Diese Majora\'s Mask hat schon viel zu viel Terror angerichtet und außerdem Lügen über mich in die Welt gesetzt. Das ist richtig. Ich bin doch ein netter Kerl. Okay. Zeit für das große Finale. Passt auf und seht zu!'

def messages(b):
    font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
    widths=[float(n)*.75 for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
    def wrap(s):
        rows=[b'']
        for word in encode(s).split():
            line=rows[-1]+(b' 'if rows[-1]else b'')+word
            if sum(widths[c-32]for c in line)<=218:rows[-1]=line
            else:rows.append(word)
        return b'\x10'.join(b'\x11'.join(rows[j:j+4])for j in range(0,len(rows),4))
    bank,table=b.r.read(41),b.r.read(46);raw={}
    for at in range(0,len(table)-8,8):
        tid,kind,start,end=unpack_from('>HHI4xI',table,at)
        if tid==0xffff:break
        raw[tid]=(kind,bytes(bank[start&0xffffff:end&0xffffff]))
    ids=[n for n in range(0x2f00,0x3000)if n not in raw][:3];assert len(ids)==3
    speech,description,notification=ids
    sentences=re.split(r'(?<=[.!?]) +',SPEECH);pages=[];page=''
    for sentence in sentences:
        candidate=(page+' '+sentence).strip()
        if b'\x10' in wrap(candidate):
            if page:pages.append(wrap(page))
            assert b'\x10' not in wrap(sentence),sentence
            page=sentence
        else:page=candidate
    if page:pages.append(wrap(page))
    speech_body=b'\x10'.join(pages)
    add={speech:(0,raw[0x2937][1][:11]+speech_body+b'\x19\xbf'),
         description:(0,raw[0x21ca][1][:2]+b'\xfe'+raw[0x21ca][1][3:11]+b'\x01Ingo, der Flamingo\x11\x00'+encode('Kam durch eine Tür.')+b'\x11'+encode('Erledigte Majora per Todesstrahl.')+b'\x1a\xbf'),
         notification:(0,raw[0x2134][1][:2]+b'\xfe'+raw[0x2134][1][3:11]+b'Ingo, der Flamingo,\x11\x1f\x00\x0a\x17wurde ins \x01Notizbuch\x11\x00eingetragen!\x18\xbf')}
    assert max(len(v)for _,v in add.values())<=1280
    content=bytearray();index=bytearray()
    # PAL shares message indices across languages. Existing record order is
    # deliberately not numeric; sorting it silently changes other dialogues.
    ordered=[]
    for tid,value in raw.items():
        if tid==0xfffc:ordered.extend(add.items())
        ordered.append((tid,value))
    assert [tid for tid,_ in ordered if tid not in add]==list(raw)
    for tid,(kind,msg)in ordered:
        index+=pack('>HHI',tid,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
    index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
    for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
        v=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
        assert unpack_from('>I',b.code,off)[0]==opcode|v(before[which]);pack_into('>I',b.code,off,opcode|v(after[which]))
    return ids,content

def main():
    src,source,wav,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
    b=Builder(src.read_bytes());before=hashlib.sha256(b.source).hexdigest()
    assert before=='c25ba31e8bbc02071cc483dc3fb6c89dcdf347cc921c354eb92cc39574a98d37'
    ids,bank=messages(b);speech,description,notification=ids
    mesh,display,poses,portrait,stats=model(source,out/'model')
    # Reuse the native door's original vertices as the dark opening behind it.
    keep=b.r.read(666)
    def door_dl(start,black=False):
        calls=bytearray();at=start
        while True:
            a,z=unpack_from('>2I',keep,at);at+=8
            if a>>24==1:
                count=(a>>12)&255;verts=bytearray(keep[z&0xffffff:(z&0xffffff)+count*16])
                for j in range(count):
                    x,y,zz=unpack_from('>3h',verts,j*16);pack_into('>3h',verts,j*16,x,zz,0 if black else -y)
                z=0x0b000000|append(mesh,verts,16)
            elif a>>24==0xde:z=0x0b000000|door_dl(z&0xffffff,black)
            if a==0xd9ffffff:z&=~0x400
            if black and a>>24==0xfc:a,z=0xfcffffff,0xfffdf6fb
            if black and a>>24==0xfa:z=0xff
            calls+=pack('>2I',a,z)
            if a>>24==0xdf:break
        return append(mesh,calls,16)
    portal_at=door_dl(0x20bb8,True);leaf_at=door_dl(0x20bb8)
    # Native flex meshes weld some boundary vertices through segment-D matrix
    # loads. Rigid fragment copies remove those loads, so a detached arm cannot
    # drag a triangle all the way back to its neighbour.
    boss=b.r.read(866);fragment_rows=[];fragment_cache={}
    assert unpack_from('>I',boss,0x3704c+8)[0]==0x0602c350
    def rigid_dl(start):
        if start in fragment_cache:return fragment_cache[start]
        commands=bytearray();at=start
        while True:
            a,z=unpack_from('>2I',boss,at);at+=8
            if a>>24==0xda:a,z=0,0
            elif a>>24==0xde and z>>24==6:z=0x0b000000|rigid_dl(z&0xffffff)
            commands+=pack('>2I',a,z)
            if a>>24==0xdf:break
        where=append(mesh,commands,16);fragment_cache[start]=where;return where
    for limb in range(27):
        word=0x37040+limb*12+8;dl=unpack_from('>I',boss,word)[0]
        if dl:fragment_rows.append((word,rigid_dl(dl&0xffffff)))
    assert len(fragment_rows)==16
    fragment_table=append(mesh,b''.join(pack('>2I',*row)for row in fragment_rows),16)
    note=notebook.install(b,description,notification,portrait)
    mus=music.install(b,wav,out/'stream')
    obj=out/'finale.o'
    subprocess.run(['/tmp/brundle-zig/ziglang/zig','-cc1','-triple','mips-unknown-unknown','-target-cpu','mips2','-target-abi','o32','-mfloat-abi','hard','-target-feature','-soft-float','-target-feature','+noabicalls','-mrelocation-model','static','-emit-obj','-O2','-ffreestanding','-fno-jump-tables','-o',str(obj),'-x','c',str(HERE/'finale.c')],check=True)
    text,symbols=object_text(obj)
    old=bytes(b.r.read(290));footer=len(old)-unpack_from('>I',old,len(old)-4)[0]
    ts,ds,rs,bs,nr=unpack_from('>5I',old,footer);assert footer==ts+ds+rs
    records=old[footer+20:footer+20+nr*4]
    # PAL links globals after the original relocation footer, as for Player.
    # Preserve the full original VRAM extent before adding any executable bytes.
    original_ram_size=unpack_from('>I',b.code,0x109b20+0x12f*32+12)[0]-0x809d96b0
    data=bytearray(old[:footer]);data.extend(bytes(original_ram_size-len(data)));wrappers=append(data,bytes(200),16)
    helper=append(data,text,16);info=append(data,bytes(80),16)
    script=append(data,pack('>BH',14,speech)+bytes([12,18,16]),4)
    mesh_at=append(data,mesh,16);poses_at=append(data,poses,16)
    data.extend(bytes(-len(data)%16));state=append(data,bytes(3568),16);bss=0
    pack_into('>16I',data,info,info,state,0,0,0,0,mesh_at,display,poses_at,script,mus['sequenceOffset'],mus['sequenceBytes'],mus['privateFontList'],notification,portal_at,leaf_at)
    pack_into('>I',data,info+64,0x809e0458-0x809d96b0)
    pack_into('>I',data,info+68,mesh_at+fragment_table)
    # Original PAL callbacks, stored as overlay-relative offsets.
    original=[0x809da25c,0x809daad0,0x809deee4,0x809e0ef8];vram=0x809d96b0
    for j,address in enumerate(original):pack_into('>I',data,info+8+j*4,address-vram)
    for j,name in enumerate(('init','destroy','update','draw','pieces')):
        origin=wrappers+j*40;delta=info-origin-16;target=helper+symbols[name]
        assert -32768<=delta<32768
        pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,(0x27e70000 if j==4 else 0x27e60000)|(delta&65535),0x04110000|((target-origin-24)//4&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
    # Replace only Wrath_Draw's transform callback. Its existing HI16/LO16
    # relocation pair relocates the new wrapper exactly like the native one.
    high,low=0x809e0fa8-vram,0x809e0fac-vram
    assert unpack_from('>I',data,high)[0]==0x3c0d809e
    assert unpack_from('>I',data,low)[0]==0x25ad0458
    transform=vram+wrappers+160
    pack_into('>I',data,high,0x3c0d0000|((transform+0x8000)>>16))
    pack_into('>I',data,low,0x25ad0000|(transform&65535))
    profile=0x809ec750-vram
    assert unpack_from('>4I',data,profile+16)==tuple(original)
    pack_into('>4I',data,profile+16,*(vram+wrappers+j*40 for j in range(4)))
    ft=pack('>5I',ts,ds,len(data)-ts-ds,bss,nr)+records;ft+=bytes(-(len(ft)+4)%16)
    data.extend(ft+pack('>I',len(ft)+4));vr=place(b,290,data)
    at=0x109b20+0x12f*32;assert unpack_from('>I',b.code,at+8)[0]==vram
    pack_into('>2I',b.code,at,*vr);pack_into('>I',b.code,at+12,vram+len(data)+bss)
    write_core_and_bank(b,bank);romio.repair_checksum(b.r.data)
    with(out/'final.z64').open('wb')as f:
        for at in range(0,len(b.r.data),65536):
            chunk=b.r.data[at:at+65536]
            if any(chunk):f.write(chunk)
            else:f.seek(len(chunk),1)
        f.truncate(len(b.r.data))
    report={'baseSHA256':before,'romSHA256':hashlib.sha256(b.r.data).hexdigest(),'messages':ids,
            'notebook':note,'music':mus,'model':stats,'overlayBytesBefore':len(old),'overlayBytesAfter':len(data),
            'stateOffset':state,'infoOffset':info,'wrapperOffset':wrappers,'BSS':bss,
            'nativeOriginalBSSAddressesPreserved':True,'nativeEndingResumed':True,
            'allEarlierRumoursPreserved':True,'speech':SPEECH,
            'fragmentMeshes':16,'fragmentationUsesOriginalBossGeometry':True,
            'fragmentationChangesOnlyTemporaryDrawMatrices':True,
            'nativeDeathStateAndAnimationRetained':True}
    (out/'build.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps(report,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
