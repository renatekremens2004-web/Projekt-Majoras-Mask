"""Cumulative Swamp Spider House quest installer; original rooms retained."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json,re
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'brundle-labor'))
from build_native import Builder,append,add_dma,headers,segment_ptr,write_scene,romio
from build import object_text
from reader import place
import quest_dialogue as qd
ACTOR=0x37
REMOVED={1:{0},4:{22},5:{21,24,29}}
LINES={'waiting':'Hier scheint ein Fluch zu wirken. Befreie dieses Haus von den Spinnen.',
       'reward':'Alle dreissig! Eine bemerkenswerte Leistung. Bitte nimm meinen Zylinder. Trage ihn und druecke Steuerkreuz unten, um im Guide nachzuschlagen.',
       'thanks':'Der Zylinder laesst dich auch die Stimmen der Tiere und der Mythensteine verstehen.',
       'five':'Die grosse Spinne zaehlt fuer fuenf Goldene Skulltulas!',
       'partial':'Die grosse Spinne ist besiegt. Die noch fehlenden Zeichen wurden hinzugefuegt.'}
def messages(b):
 previous=qd.LINES;qd.LINES=LINES
 try:ids,index,bank=qd.messages(b.r.read(46),b.r.read(41))
 finally:qd.LINES=previous
 # Retain message IDs/control headers and update Truth-mask descriptions.
 font=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
 widths=[int(float(x)*.75)for x in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
 updated=bytearray();newindex=bytearray()
 for pos in range(0,len(index)-8,8):
  mid,style,start,end=u('>HHI4xI',index,pos)
  if mid==0xffff:break
  raw=bank[start&0xffffff:end&0xffffff];header=raw[:11]
  if mid==0x8a:
   raw=header+b'\x17'+qd.text_body('Du hast den Layton-Zylinder erhalten! Er versteht Tiere und Mythen-Steine. Trage ihn und druecke Steuerkreuz unten fuer den Guide.',widths)
   raw=raw.replace(b'Layton-Zylinder',b'\x01Layton-Zylinder\x00')
  elif mid==0x1736:raw=header+qd.text_body('Layton-Zylinder: Liest Tier- und Mythenstein-Gedanken. Tragen + Steuerkreuz unten: Guide oeffnen.',widths)
  elif mid==0x1fda:raw=header+b'\x1ei\x83'+qd.text_body('Ich glaube, das ist Laytons Zylinder...',widths)
  elif mid==0x2103:raw=header+qd.text_body('Professor Layton verwahrt im Sumpf-Spinnenhaus einen besonderen Zylinder...',widths)
  if mid in(0x8a,0x1736,0x2103,ids['five'],ids['partial']):raw=bytes(raw).rstrip(b'\0').removesuffix(b'\x19\xbf')+b'\xbf' if bytes(raw).rstrip(b'\0').endswith(b'\x19\xbf') else raw
  newindex.extend(pack('>HHI',mid,style,0x07000000|len(updated)));updated.extend(raw);updated.extend(bytes(-len(updated)%4))
 newindex.extend(pack('>HHI',0xffff,0,0x07000000|len(updated)));index,bank=newindex,updated
 old=b.r.entries[46][:2];new=place(b,46,index,compress=False)
 for off,op,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
  upper=op>>26==15;value=lambda v:(((v+0x8000)>>16)if upper else v)&65535
  assert u('>I',b.code,off)[0]==op|value(old[which]);pack_into('>I',b.code,off,op|value(new[which]))
 # Message DMA41 uses an implicit end at the following core bank in PAL.
 from build_quest import write_core_and_bank
 write_core_and_bank(b,bank)
 return ids

def install(b,root):
 cached=bytes(b.r.read(1564));b.erase(1564);b.place(1564,cached,grow=False);assert bytes(b.r.read(1564))==cached
 ids=messages(b);code,sym=object_text(root/'actor.o');ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code
 profile=append(data,bytes(32),16);info=append(data,bytes(176),16)
 for role,directory in enumerate(('baked','spider-baked')):
  m=json.loads((root/directory/'mesh.json').read_text());anchor=append(data,(root/directory/'mesh.bin').read_bytes(),16);at=info+role*88
  pack_into('>6I',data,at,anchor-at,m['display'],m['rig'],m['frames'],m['bones'],m['pool'])
  collider=bytearray(44)
  if role:
   collider[:6]=bytes([0,0,9,0,0,1]);pack_into('>I',collider,0x14,0x3820);collider[0x1d]=1;pack_into('>3h',collider,32,30,36,0)
  else:
   collider=bytearray(b.r.read(281)[0xe70:0xe9c]);pack_into('>3h',collider,32,12,70,0)
  data[at+24:at+68]=collider
  if role:pack_into('>4H',data,at+80,ids['five'],ids['partial'],0,0)
  else:
   for j,key in enumerate(('waiting','reward','thanks')):
    script=pack('>BH',0x0e,ids[key])+b'\x0c\x12'
    if j==1:script+=pack('>BHH',6,0x8a,0)+pack('>BH',0x2f,0)+b'\x2e\x12'+pack('>BH',0x11,0x2240)
    script+=b'\x10';s=append(data,script);pack_into('>I',data,at+68+j*4,s-at)
   pack_into('>4H',data,at+80,ids['waiting'],ids['reward'],ids['thanks'],0)
 for j,name in enumerate(('init','destroy','update','draw')):
  origin=j*40;delta=(160+sym[name]-origin-24)//4
  pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|(info-origin-16),0x04110000|(delta&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
 base=0x80c60000;pack_into('>HBBIHHI4I',data,profile,ACTOR,4,0,0x39,1,0,0x1e0+55*128,*(base+j*40 for j in range(4)))
 data.extend(bytes(-len(data)%16));ft=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+pack('>I',len(ft)+4))
 slot,vr=add_dma(b,data);entry=0x109b20+ACTOR*32;assert b.code[entry:entry+32]==bytes(32)
 pack_into('>8I',b.code,entry,*vr,base,base+len(data),0,base+profile,0,0)
 scene=bytearray(b.r.read(1305));removals=[]
 for roomno in(0,1,4,5):
  slot=1306+roomno;room=bytearray(b.r.read(slot));old=b.r.entries[slot][:2];lists={}
  for at,op,n,ptr in list(headers(room)):
   if op!=1:continue
   p=ptr&0xffffff
   if p not in lists:
    actors=[]
    for k in range(n):
     raw=room[p+k*16:p+(k+1)*16];aid=u('>H',raw)[0]&0xfff;params=u('>H',raw,14)[0]
     if roomno==0 and aid in(0x20b,0xd4):continue
     if aid==0x50 and ((params&0xfc)>>2)in REMOVED.get(roomno,set()):removals.append([roomno,(params&0xfc)>>2]);continue
     actors.append(raw)
    if roomno in(0,5):actors.append(pack('>H6hH',ACTOR,*((-81,120,-67)if roomno==0 else(-190,120,-2610)),7,0,127,int(roomno==5)))
    lists[p]=(append(room,b''.join(actors)),len(actors))
   newat,nn=lists[p];room[at+1]=nn;pack_into('>I',room,at+4,segment_ptr(3,newat))
  new=place(b,slot,room)
  for at,op,n,ptr in headers(scene,2):
   if op==4:
    for k in range(n):
     pos=(ptr&0xffffff)+k*8
     if u('>2I',scene,pos)==old:pack_into('>2I',scene,pos,*new)
 assert sorted(set(map(tuple,removals)))==[(1,0),(4,22),(5,21),(5,24),(5,29)],removals
 write_scene(b,0x27,place(b,1305,scene));return {'removed':removals,'nativeActorBytes':len(data),'dialogueIds':ids}
if __name__=='__main__':
 source,root,out=map(Path,sys.argv[1:]);b=Builder(source.read_bytes());print(install(b,root),flush=True);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);out.write_bytes(b.r.data)
