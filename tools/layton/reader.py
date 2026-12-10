"""Install the native guide reader while retaining existing Player hooks."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'brundle-labor'))
from build_native import append,romio
from build import object_text,yaz
sys.path.insert(0,str(T/'telepod'));from space import make_room
from PIL import Image,ImageDraw,ImageFont

def place(b,slot,data,**kwargs):
 try:return b.place(slot,data,**kwargs)
 except AssertionError as e:
  if e.args[0][0]!='no verified free space':raise
  if b.r.entries[1564][3]==0:
   cached=bytes(b.r.read(1564));b.erase(1564);b.place(1564,cached,grow=False);assert bytes(b.r.read(1564))==cached
  else:make_room(b,len(yaz(bytes(data)))+64)
  return b.place(slot,data,**kwargs)

def add_page(b,data):
 import re
 stored=yaz(bytes(data));stored=stored+bytes([255])*(-len(stored)%16)
 # Streamed pages use physical Yaz0 addresses, avoiding extra DMA-table rows.
 ranges=sorted((e[2],e[3]or e[2]+e[1]-e[0])for e in b.r.entries if e[2]not in(0,0xffffffff))
 if hasattr(b,'guide_cursor'):
  address=(b.guide_cursor+15)&~15;b.guide_cursor=address+len(stored)
 else:
  address=None;end=0
  for left,right in ranges+[(len(b.r.data),len(b.r.data))]:
   if left>end:
    for match in re.finditer(b'\x00{16,}',b.r.data[end:left]):
     a=(end+match.start()+15)&~15
     if end+match.end()-a>=len(stored):address=a;break
   if address is not None:break
   end=max(end,right)
  if address is None:
   area=make_room(b,len(stored)+32)['freedVerifiedZeroSpan'];address=(area[0]+15)&~15
 assert not any(b.r.data[address:address+len(stored)])
 b.r.data[address:address+len(stored)]=stored
 # Temporary allocator reservation only; never writes a fake DMA-table entry.
 b.r.entries.append((0,0,address,address+len(stored)))
 return address,len(stored)

def install(b,pages,obj):
 original_entries=len(b.r.entries)
 page_files=sorted(pages.glob('page-*.i4'),key=lambda p:int(p.stem.split('-')[-1]))
 count=len(page_files)
 if count>16:
  b.guide_cursor=len(b.r.data);b.r.data.extend(bytes(128*1024*1024-len(b.r.data)))
 page_ranges=[add_page(b,p.read_bytes()) for p in page_files]
 vrom=[a for a,n in page_ranges]
 sizes=[n for a,n in page_ranges]
 assert count>0
 old=bytearray(b.r.read(56));fs=u('>I',old,len(old)-4)[0];ft=bytearray(old[-fs:]);ts,ds,rs,bs,nr=u('>5I',ft);assert bs==0
 end=len(old)-fs;data=old[:end]
 # PAL links Player globals AFTER the original relocation footer, not directly
 # after its .rodata. Preserve their original addresses when moving the footer.
 # Existing cumulative builds had those globals inside the disposable footer.
 native_bss_end=0x80862290-0x8082d140
 if len(data)<native_bss_end:data.extend(bytes(native_bss_end-len(data)))
 wrapper=append(data,bytes(80),16);code,sym=object_text(obj);code_at=append(data,code,16);info=append(data,bytes(24+count*8),16)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9)
 def pack_image(im):
  raw=bytearray()
  for tx in range(im.width//64):
   for y in range(16):
    for x in range(0,64,2):raw.append((im.getpixel((tx*64+x,y))>>4)<<4|im.getpixel((tx*64+x+1,y))>>4)
  return raw
 im=Image.new('L',(320,16),0);d=ImageDraw.Draw(im);d.text((40,1),f'/{count}   L/R: Seite   A: Zoom   B: Zurück',font=font,fill=255)
 legend=append(data,pack_image(im),16);digits=bytearray()
 for n in range(10):
  im=Image.new('L',(64,16),0);ImageDraw.Draw(im).text((0,1),str(n),font=font,fill=255);digits.extend(pack_image(im))
 digit=append(data,digits,16);data.extend(bytes(-len(data)%16));bss_start=len(data)
 page_words=[v for pair in page_ranges for v in pair]
 pack_into('>'+str(6+count*2)+'I',data,info,count,bss_start-info,legend-info,8,10,digit-info,*page_words)
 for i,name in enumerate(('bookUpdate','bookDraw')):
  origin=wrapper+i*40;delta=(code_at+sym[name]-origin-24)//4
  pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e50000|((info-origin-16)&65535),0x04110000|(delta&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
 pack_into('>II',ft,8,len(data)-ts-ds,204864);data.extend(ft)
 vr=place(b,56,data);base=0x8082d140;pack_into('>4I',b.code,0x12348c+4,*vr,base,base+len(data)+204864)
 # PAL stores these scene identifiers only as debug names. Keep pointers/tables intact.
 cave=0x1300d0;assert b.code[cave:cave+16]==b'Z2_SONCHONOIE\0\0\0'
 def jal(addr):return 0x0c000000|((addr>>2)&0x3ffffff)
 for i,(site,original) in enumerate(((0x8016a10c,0x80168f54),(0x8016a1c0,0x80169f1c))):
  at=cave+i*128;target=base+wrapper+i*40;words=[];labels={};fixups=[]
  def emit(*values):words.extend(values)
  def branch(word,label):fixups.append((len(words),label));emit(word,0)
  emit(0x27bdffe0,0xafbf001c,0xafa40010)
  if i==1:emit(jal(original),0,0x8fa40010)
  emit(0x3c080001,0x00884021,0x95086f1c)
  branch(0x15000000,'original' if i==0 else 'end')
  emit(0x3c040000|(target>>16),0x34840000|(target&65535),jal(0x80164a48),0)
  branch(0x10400000,'original' if i==0 else 'end')
  emit(0x8fa40010,0x0040f809,0)
  if i==0:
   branch(0x14400000,'end')
   labels['original']=len(words);emit(jal(original),0x8fa40010)
  labels['end']=len(words);emit(0x8fbf001c,0x27bd0020,0x03e00008,0)
  for index,label in fixups:words[index]|=(labels[label]-index-1)&65535
  assert len(words)<=32,len(words)
  pack_into('>'+str(len(words))+'I',b.code,at,*words)
  off=site-0x800a5fe0;assert u('>I',b.code,off)[0]==jal(original);pack_into('>I',b.code,off,jal(0x800a5fe0+at))
 del b.r.entries[original_entries:]
 return {'pages':count,'playerBss':204864,'wrapper':hex(base+wrapper),'coreCave':hex(0x800a5fe0+cave)}
