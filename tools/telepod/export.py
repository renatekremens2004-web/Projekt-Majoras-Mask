"""Verified update and cumulative BPS export; never distribute the ROM."""
from pathlib import Path
import sys,hashlib,numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/joko-klaas'))
from export_bps import cumulative_patch,BpsWriter
import romio
old=Path(sys.argv[1]).read_bytes();new=Path(sys.argv[2]).read_bytes();clean=(ROOT/'basis/mm-pal-rev1.z64').read_bytes()
full=cumulative_patch(clean,(ROOT/'patches/Doctor-in-Termina-Korrektur3-Komplettpatch.bps').read_bytes(),old,new)
assert romio.apply_bps(clean,full)==new
changed=np.flatnonzero(np.frombuffer(old,dtype=np.uint8)!=np.frombuffer(new,dtype=np.uint8));w=BpsWriter(len(old),len(new))
for g in np.split(changed,np.flatnonzero(np.diff(changed)>16)+1):
 if len(g):a,b=int(g[0]),int(g[-1])+1;w.emit(0,a-w.position);w.literal(new[a:b])
w.emit(0,len(new)-w.position);update=w.finish(old,new);assert romio.apply_bps(old,update)==new
(ROOT/'patches/Telepod-Kuriositaetenladen-Komplettpatch.bps').write_bytes(full)
(ROOT/'patches/Telepod-Kuriositaetenladen-Update.bps').write_bytes(update)
print('PASS full and update BPS reproduce',hashlib.sha256(new).hexdigest(),'exactly.',len(full),len(update),'bytes')

if len(sys.argv)>3:
 previous=Path(sys.argv[3]).read_bytes()
 assert hashlib.sha256(previous).hexdigest()in ['befe64c6c5a091cd2a20acc2cce99cbe487ae699ec9b211d9a74c2d4a0aa2835','b5b391e80b95c0922eaca6f1e6bf4f76d0c418397963b1cf6035060d23ff00f6']
 prefix=sys.argv[4]if len(sys.argv)>4 else 'Telepod-N64-Korrektur'
 changed=np.flatnonzero(np.frombuffer(previous,dtype=np.uint8)!=np.frombuffer(new,dtype=np.uint8));w=BpsWriter(len(previous),len(new))
 for g in np.split(changed,np.flatnonzero(np.diff(changed)>16)+1):
  if len(g):a,b=int(g[0]),int(g[-1])+1;w.emit(0,a-w.position);w.literal(new[a:b])
 w.emit(0,len(new)-w.position);p=w.finish(previous,new);assert romio.apply_bps(previous,p)==new
 (ROOT/'patches'/(prefix+'-Update.bps')).write_bytes(p)
 (ROOT/'patches'/(prefix+'-Komplettpatch.bps')).write_bytes(full)
 print('PASS model update from previous Telepod ROM reproduces target exactly.',len(p),'bytes')
