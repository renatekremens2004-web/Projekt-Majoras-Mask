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
