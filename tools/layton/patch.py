"""Extend a verified cumulative BPS with a run-compressed guide tail."""
from pathlib import Path
import sys,re
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'joko-klaas'))
from export_bps import cumulative_patch,BpsReader,BpsWriter
from romio import apply_bps

def expanded_patch(clean,previous_patch,previous,target):
 assert len(target)>=len(previous)
 prefix=cumulative_patch(clean,previous_patch,previous,target[:len(previous)])
 output=BpsWriter(len(clean),len(target))
 for at,size,mode,start in BpsReader(prefix).commands():output.emit(mode,size,start,prefix[start:start+size]if mode==1 else None)
 data=target[len(previous):];last=0
 for match in re.finditer(b'\x00{64,}',data):
  output.literal(data[last:match.start()]);output.literal(match[0]);last=match.end()
 output.literal(data[last:]);patch=output.finish(clean,target)
 assert apply_bps(clean,patch)==target
 return patch

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description=__doc__)
 for name in('clean','previous_patch','previous_rom','target_rom','output'):ap.add_argument(name,type=Path)
 a=ap.parse_args();a.output.write_bytes(expanded_patch(a.clean.read_bytes(),a.previous_patch.read_bytes(),a.previous_rom.read_bytes(),a.target_rom.read_bytes()))
