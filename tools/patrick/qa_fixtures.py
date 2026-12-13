"""Isolated validation fixtures; these scene shortcuts never enter production."""
from pathlib import Path
from struct import unpack_from as u,pack_into
import sys
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder,get_command,write_scene,romio
from reader import place
src,dst=map(Path,sys.argv[1:]);b=Builder(src.read_bytes());v=u('>2I',b.code,0x11e980+0x49*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==v);s=bytearray(b.r.read(ss));_,_,p=get_command(s,0,0);pack_into('>3h',s,p+16+2,-600,105,0);pack_into('>h',s,p+16+10,0);pack_into('>H',s,p+16+14,0xdff);_,_,p=get_command(s,0,6);s[p+2]=1;s[p+3]=0;write_scene(b,0x49,place(b,ss,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);dst.write_bytes(b.r.data)
