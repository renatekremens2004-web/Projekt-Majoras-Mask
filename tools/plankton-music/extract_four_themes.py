"""Export four requested original scores from the supplied Krusty Krab NDS ROM.
ROM.nds OUT; requires ndspy/mido. Notes come from SSEQ, not audio transcription.
"""
from pathlib import Path
import hashlib,json,struct,sys
from ndspy import soundArchive
from extract_ds import export_midi

romfile,out=map(Path,sys.argv[1:]);rom=romfile.read_bytes();out.mkdir(parents=True,exist_ok=True)
wanted={'SEQ_BMovie_level_theme_':'BMovie-Level','SEQ_level_completed':'Level-Completed','SEQ_BMovie_chase_theme_':'BMovie-Chase','SEQ_Invincible':'Invincible'}
result={};at=0
while True:
    at=rom.find(b'SDAT',at)
    if at<0:break
    if at+12>len(rom):break
    n=struct.unpack_from('<I',rom,at+8)[0]
    try:archive=soundArchive.SDAT(rom[at:at+n])
    except Exception:at+=4;continue
    for name,sequence in archive.sequences:
        if name not in wanted:continue
        slug=wanted[name];assert slug not in result
        (out/(slug+'-Original.sseq')).write_bytes(sequence.save()[0])
        report=export_midi(sequence,out/(slug+'-Original.mid'),require_loop=name!='SEQ_level_completed')
        report.update(sourceSequence=name,sdatRomOffset=at,sourceROMSHA256=hashlib.sha256(rom).hexdigest(),bankID=sequence.bankID)
        result[slug]=report
    at+=max(n,4)
assert len(result)==4,'Requested sequence missing from this ROM'
(out/'extraction.json').write_text(json.dumps(result,indent=2))
for slug,r in result.items():print(slug,len(r['voices']),'voices',r['note_count'],'notes','loop'if r['loop_ticks']else'one-shot')
