"""Add only the requested German PAL dialogue rumours. No Flamingo actor/reveal.
BASE.z64 OUT; original NPC scripts, headers, event endings and choices stay intact.
"""
from pathlib import Path
from struct import unpack_from,pack
import hashlib,json,re,sys
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,romio
from build_quest import write_core_and_bank
from quest_dialogue import encode
BASE,OUT=map(Path,sys.argv[1:]);OUT.mkdir(parents=True,exist_ok=True)
b=Builder(BASE.read_bytes());base_sha=hashlib.sha256(b.source).hexdigest()
assert base_sha=='b17eb30af94389bc07628c3ebbbf1343c3bc97f716e684ded78480a6794308c5'
lines=json.loads(Path(__file__).with_name('lines.json').read_text());replacements={int(t,16):line for line in lines for t in line['ids']};assert len(lines)==14 and len(replacements)==15
font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
width=[float(s)*.75 for s in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]

def wrap(text):
    rows=[b'']
    for word in encode(text).split():
        candidate=rows[-1]+(b' 'if rows[-1]else b'')+word
        assert all(32<=c<192 for c in candidate)
        if sum(width[c-32]for c in candidate)<=218:rows[-1]=candidate
        else:rows.append(word)
    assert all(sum(width[c-32]for c in row)<=218 for row in rows)
    pages=[b'\x11'.join(rows[a:a+4])for a in range(0,len(rows),4)]
    return b'\x10'.join(pages),rows,len(pages)

oldbank,table=b.r.read(41),b.r.read(46);content=bytearray();index=bytearray();changes=[];old_messages={};new_messages={}
for at in range(0,len(table)-8,8):
    tid,kind,start,end=unpack_from('>HHI4xI',table,at)
    if tid==0xffff:break
    old=bytes(oldbank[start&0xffffff:end&0xffffff]);new=old;old_messages[tid]=old
    if tid in replacements:
        line=replacements[tid];stop=old.rfind(b'\xbf');assert stop>=11 and not any(old[stop+1:])
        body=old[11:stop];terminal=b''
        if body and body[-1]in(0x15,0x19,0x1a,0xe0):terminal=body[-1:];body=body[:-1]
        # No choices, auto-fades, timers, prices or input widgets in these slots.
        assert not any(c in body for c in(0xc2,0xc3,0xcc,0xd0,0xd1,0xd5))
        addition,rows,pages=wrap(line['text'])
        if line['mode']=='append':newbody=body+b'\x10\x00'+addition
        elif line['mode']=='prepend':newbody=addition+b'\x10\x00'+body
        else:newbody=addition
        new=old[:11]+newbody+terminal+b'\xbf';new=new.ljust((len(new)+3)&~3,b'\0')
        assert len(new)<=1280,(tid,len(new)) # Native Font.msgBuf capacity.
        assert new[:11]==old[:11]and new.rstrip(b'\0').endswith(terminal+b'\xbf')
        if line['mode']in('append','prepend'):assert body in newbody
        changes.append({'id':f'{tid:04X}','speaker':line['speaker'],'key':line['key'],'mode':line['mode'],'text':line['text'],'newRumourPages':pages,'newRumourLines':[r.decode('latin1')for r in rows],'maximumRumourLinePixels':max(sum(width[c-32]for c in row)for row in rows),'messageBytesBefore':len(old),'messageBytesAfter':len(new),'nativeHeaderUnchanged':True,'nativeFinalControl':terminal.hex(),'nativeFinalControlPreserved':True})
    index.extend(pack('>HHI',tid,kind,0x07000000|len(content)));content.extend(new);new_messages[tid]=new
index.extend(pack('>HHI',0xffff,0,0x07000000|len(content)));assert len(changes)==15
# Exactly the same table record count and VROM extent: code references remain.
assert len(index)==len(table)
b.place(46,index,grow=False,compress=False)
assert new_messages.keys()==old_messages.keys()
assert all(new_messages[i]==raw for i,raw in old_messages.items()if i not in replacements)
old_code=bytes(b.code);write_core_and_bank(b,content);assert bytes(b.code)==old_code
romio.repair_checksum(b.r.data)
prior=Builder(BASE.read_bytes())
for i,(x,y)in enumerate(zip(prior.r.entries,b.r.entries)):
    if i in(2,41,46,49):continue
    assert x==y,(i,'DMA entry')
    if x[2]in(0,0xffffffff):continue
    end=x[3]or x[2]+x[1]-x[0]
    assert prior.r.data[x[2]:end]==b.r.data[x[2]:end],(i,'DMA data')
assert bytes(prior.code)==bytes(b.code)
with(OUT/'final.z64').open('wb')as f:
    for at in range(0,len(b.r.data),65536):
        chunk=b.r.data[at:at+65536]
        if any(chunk):f.write(chunk)
        else:f.seek(len(chunk),1)
    f.truncate(len(b.r.data))
report={'baseSHA256':base_sha,'romSHA256':hashlib.sha256(b.r.data).hexdigest(),'speakers':14,'changedMessages':15,'unchangedMessages':len(old_messages)-15,'allOtherMessageBytesUnchanged':True,'messageIDsAndTableVROMUnchanged':True,'completeCoreCodeUnchanged':True,'allActorsScenesObjectsMusicAndQuestScriptsUnchanged':True,'flamingoModelInstalled':False,'flamingoRevealImplemented':False,'modelOnlyStoredForLater':True,'bankGrowthBytes':len(content)-len(oldbank),'changedDMA':[2,41,46,49],'maximumMessageBytes':max(x['messageBytesAfter']for x in changes),'changes':changes}
(OUT/'build.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in report.items()if k!='changes'},indent=2))
