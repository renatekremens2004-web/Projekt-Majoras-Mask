"""Install Spider Dance in the unused silent sequence 0x68, only in the swamp house."""
from pathlib import Path
from struct import pack_into,unpack_from as u
from build_native import add_dma,headers,write_scene
from reader import place
ID=0x68

def install(b,sequence):
 entry=0x132ef0+ID*16;assert u('>2I',b.code,entry)==(0x3f470,16)
 sequence=sequence.ljust((len(sequence)+15)&~15,b'\0');slot,vr=add_dma(b,sequence,compress=False)
 physical=b.r.entries[slot][2];seqbase=b.r.entries[4][2];pack_into('>2IH',b.code,entry,physical-seqbase,len(sequence),0x0202)
 mapping=u('>H',b.code,0x132cd0+ID*2)[0];assert [j for j in range(128)if u('>H',b.code,0x132cd0+j*2)[0]==mapping]==[ID]
 at=0x132cd0+mapping;assert b.code[at:at+2]==bytes([1,19]);b.code[at+1]=3
 scene=bytearray(b.r.read(1305))
 for at,cmd,n,p in headers(scene,2):
  if cmd==0x15:scene[at+6:at+8]=bytes([0xff,ID])
 write_scene(b,0x27,place(b,1305,scene));return {'sequenceId':ID,'bytes':len(sequence),'font':3,'slot':slot}
