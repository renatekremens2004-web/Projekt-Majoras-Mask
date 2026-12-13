"""Produce and verify a clean-PAL11 cumulative BPS without publishing a ROM."""
from pathlib import Path
import hashlib,sys,json
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'joko-klaas')]
from patch import expanded_patch
from romio import apply_bps
base,oldpatch,target,out=map(Path,sys.argv[1:]);expected='f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'
clean=next(p for p in Path('/workspace/attachments').rglob('*.z64')if hashlib.sha256(p.read_bytes()).hexdigest()==expected)
a,b,c,d=clean.read_bytes(),oldpatch.read_bytes(),base.read_bytes(),target.read_bytes();assert apply_bps(a,b)==c
result=expanded_patch(a,b,c,d);out.write_bytes(result);assert apply_bps(a,result)==d
report={'cleanSHA256':expected,'baseSHA256':hashlib.sha256(c).hexdigest(),'targetSHA256':hashlib.sha256(d).hexdigest(),'patchSHA256':hashlib.sha256(result).hexdigest(),'bytes':len(result),'cleanROMRoundTripExact':True};out.with_suffix('.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
