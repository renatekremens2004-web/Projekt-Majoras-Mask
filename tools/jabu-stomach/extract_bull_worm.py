from pathlib import Path
import sys,struct,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'plankton-music'))
from ndspy import soundArchive
from extract_ds import export_midi,export_sf2
rom=Path(sys.argv[1]).read_bytes();out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
p=0;found=[]
while True:
 p=rom.find(b'SDAT',p)
 if p<0:break
 n=struct.unpack_from('<I',rom,p+8)[0]
 try:a=soundArchive.SDAT(rom[p:p+n])
 except Exception:p+=4;continue
 print('SDAT',hex(p),'sequences',len(a.sequences));print([name for name,s in a.sequences]);found.append((p,a));p+=n
matches=[(off,a,n,s)for off,a in found for n,s in a.sequences if n.lower()=='seq_bull_worm_level_theme'];print('MATCH',[(hex(o),n)for o,a,n,s in matches]);assert len(matches)==1
pos,a,name,s=matches[0];(out/'Bull-Worm-Original.sseq').write_bytes(s.save()[0]);report=export_midi(s,out/'Bull-Worm-Original.mid');report.update(sourceSequence=name,sdatRomOffset=pos,sourceROMSHA256=hashlib.sha256(rom).hexdigest());bank=a.banks[s.bankID][1];print('BANK',s.bankID,bank.waveArchiveIDs)
wid=next(x for x in bank.waveArchiveIDs if x is not None);waves=a.waveArchives[wid][1].waves
report['soundfont']=export_sf2(bank,waves,out/'Bull-Worm-Original.sf2');(out/'extraction.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
