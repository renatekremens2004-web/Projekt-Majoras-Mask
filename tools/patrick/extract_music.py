from pathlib import Path
import sys,struct,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'plankton-music'))
from ndspy import soundArchive
from extract_ds import export_midi,export_sf2
src,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);rom=src.read_bytes();p=0;matches=[]
while True:
 p=rom.find(b'SDAT',p)
 if p<0:break
 n=struct.unpack_from('<I',rom,p+8)[0]
 try:a=soundArchive.SDAT(rom[p:p+n])
 except Exception:p+=4;continue
 matches.extend((p,a,name,s)for name,s in a.sequences if name.lower()=='seq_space_action_minigame_theme');p+=n
assert len(matches)==1
pos,a,name,s=matches[0];(out/'Patrick-Original.sseq').write_bytes(s.save()[0]);r=export_midi(s,out/'Patrick-Original.mid');r.update(sourceSequence=name,sdatRomOffset=pos,sourceROMSHA256=hashlib.sha256(rom).hexdigest());bank=a.banks[s.bankID][1];print('BANK',s.bankID,bank.waveArchiveIDs);wid=next(x for x in bank.waveArchiveIDs if x is not None);waves=a.waveArchives[wid][1].waves;r['soundfont']=export_sf2(bank,waves,out/'Patrick-DS-Original.sf2');(out/'extraction.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
