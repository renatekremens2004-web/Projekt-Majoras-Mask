"""Add the two dialogue pages preceding the ordinary Song of Healing retry."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,romio
from reader import place
from quest_dialogue import encode
from build_quest import write_core_and_bank
src,out=map(Path,sys.argv[1:]);b=Builder(src.read_bytes());bank,table=b.r.read(41),b.r.read(46);messages={}
for at in range(0,len(table)-8,8):
 tid,kind,s,end=u('>HHI4xI',table,at)
 if tid==0xffff:break
 messages[tid]=(kind,bytes(bank[s&0xffffff:end&0xffffff]))
add={}
for tid,lines in [(0x2f8d,['Junge, wie sollen wir das auf','diesem scheiß Saxofon spielen??']),(0x2f8e,['Na gut, dann probier es doch','mal mit der simplen Version.'])]:
 assert tid not in messages
 add[tid]=(0,messages[0x2937][1][:11]+b'\x11'.join(encode(t)for t in lines)+b'\x19\xbf')
content=bytearray();index=bytearray();ordered=[]
for key,value in messages.items():
 if key==0xfffc:ordered+=list(add.items())
 ordered.append((key,value))
for key,(kind,msg)in ordered:
 index+=pack('>HHI',key,kind,0x07000000|len(content));content+=msg.ljust((len(msg)+3)&~3,b'\0')
index+=pack('>HHI',0xffff,0,0x07000000|len(content));before=b.r.entries[46][:2];after=place(b,46,index,compress=False)
for off,opcode,which in((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),(0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
 val=lambda n:(((n+0x8000)>>16)if opcode>>26==15 else n)&65535
 assert u('>I',b.code,off)[0]==opcode|val(before[which]);pack_into('>I',b.code,off,opcode|val(after[which]))
write_core_and_bank(b,bytes(content));romio.repair_checksum(b.r.data);out.write_bytes(b.r.data)
