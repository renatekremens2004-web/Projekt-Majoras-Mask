"""Rebase on the last verified Wizrobe-Gekko BPS and verify both targets."""
from pathlib import Path
import hashlib,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'joko-klaas'))
from export_bps import cumulative_patch
import romio
romio.DMA_OFFSET=0x1a8d0
clean,prior,folder,release=map(Path,sys.argv[1:])
release.mkdir(exist_ok=True,parents=True)
base=clean.read_bytes()
assert hashlib.md5(base).hexdigest()=='beccfded43a2f159d03555027462a950'
bps=prior.read_bytes()
old=romio.apply_bps(base,bps)
assert hashlib.sha256(old).hexdigest()=='0a00defe0093d044e0351301d786422670692d8637b0ad2f2405ce504583147e'
r=romio.Rom(old)
report={}
for kind,filename in [('final','Projekt-Aktuell-PT-PAL11'),('test','PT-Zora-Halle-Test-PAL11')]:
 target=(folder/(kind+'.z64')).read_bytes()
 check=romio.Rom(target)
 changed=[n for n,e in enumerate(r.entries)if e!=check.entries[n] or (e[2] and check.data[e[2]:e[3]or e[2]+e[1]-e[0]]!=r.data[e[2]:e[3]or e[2]+e[1]-e[0]])]
 assert set(changed)<={2,41,46,49,1343,1344},changed
 patch=cumulative_patch(base,bps,old,target)
 (release/(filename+'.bps')).write_bytes(patch)
 report[filename]=dict(changedDMA=changed,sha256=hashlib.sha256(patch).hexdigest(),target=hashlib.sha256(target).hexdigest(),roundtrip=True)
 print(report[filename],flush=True)
(release/'BPS.json').write_text(json.dumps(report,indent=2))
