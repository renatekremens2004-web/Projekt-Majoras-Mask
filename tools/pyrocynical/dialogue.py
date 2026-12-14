"""Install the daily dialogue without touching the approved model bank."""
from pathlib import Path
import sys,struct,json,hashlib,re
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,append,romio,HERE
from reader import place
from build import object_text
from quest_dialogue import encode
src,obj,dialogues,out=map(Path,sys.argv[1:]);b=Builder(src.read_bytes());lines=json.loads(dialogues.read_text());bank=b.r.read(41);table=b.r.read(46)
font=(HERE.parent/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
widths=[int(float(s)*.75)for s in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
used={struct.unpack_from('>H',table,at)[0]for at in range(0,len(table),8)}
ids=[];messages=[]
for key in('day1','day2'):
 mid=next(n for n in range(0x2f80,0x2fd0)if n not in used);used.add(mid);ids.append(mid)
 encoded=[encode(line)for line in lines[key]];assert len(encoded)<=4
 assert all(sum(widths[ch-32]for ch in line)<=219 for line in encoded)
 messages.append(b'\x11'.join(encoded)+b'\x19\xbf')
output,index=bytearray(),bytearray();header=None
for at in range(0,len(table)-8,8):
 mid,style,start,end=struct.unpack_from('>HHI4xI',table,at);raw=bank[start&0xffffff:end&0xffffff]
 if mid==0x2937:header=raw[:11]
 if mid==0xfffc:
  assert header is not None
  for new_id,body in zip(ids,messages):
   text=header+body;index.extend(struct.pack('>HHI',new_id,0,0x07000000|len(output)));output.extend(text.ljust((len(text)+3)&~3,b'\0'))
 index.extend(struct.pack('>HHI',mid,style,0x07000000|len(output)));output.extend(raw)
index.extend(struct.pack('>HHI',0xffff,0,0x07000000|len(output)))
oldv=b.r.entries[46][:2];newv=place(b,46,index,compress=False)
# The PAL message loader uses the fixed German-bank VROM base.
bank_base=b.r.entries[41][0];place(b,41,output,grow=False,compress=False);assert b.r.entries[41][0]==bank_base
for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 high=opcode>>26==15;value=lambda n:(((n+0x8000)>>16)if high else n)&0xffff
 assert struct.unpack_from('>I',b.code,off)[0]==opcode|value(oldv[which])
 struct.pack_into('>I',b.code,off,opcode|value(newv[which]))
ent=0x109b20+0x31*32;vs,ve,base,end,_,prof,_,_=struct.unpack_from('>8I',b.code,ent);old=bytes(b.r.read(1583));oi=16+struct.unpack_from('>h',old,18)[0];meta=bytearray(old[oi:oi+280])
assert meta[88:112]==bytes(24),'Rebuild dialogue from the approved model baseline, not an already patched dialogue build'
for variant,mid in enumerate((ids[0],ids[1],ids[1])):meta[88+variant*8:96+variant*8]=bytes((14,mid>>8,mid&255,12,18,16,0,0))
code,sym=object_text(obj);ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,old[prof-base:prof-base+32],16);info=append(data,meta,16)
for j,name in enumerate(('init','destroy','update','draw')):
 origin=j*40;distance=(160+sym[name]-origin-24)//4;imm=info-origin-16;assert -32768<=imm<32768
 struct.pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(imm&65535),0x04110000|(distance&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
struct.pack_into('>I4I',data,profile+12,0x200,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=struct.pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+struct.pack('>I',len(ft)+4));vr=place(b,1583,data);struct.pack_into('>8I',b.code,ent,*vr,base,base+len(data),0,base+profile,0,0)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);out.write_bytes(b.r.data)
report={'sourceSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(b.r.data).hexdigest(),'day1TextID':hex(ids[0]),'day2TextID':hex(ids[1]),'day3UsesDay2UntilFurtherDialogue':True,'approvedRoomAndModelByteExact':True,'dialogues':lines}
out.with_suffix('.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps(report,indent=2,ensure_ascii=False))
