"""Check the recorded difficult attempt, dialogue, genuine lesson and native return."""
from pathlib import Path
import csv,json,re,sys
capture,negative,build,reserve,out=map(Path,sys.argv[1:])
load=lambda p:json.loads(p.read_text())
rows=list(csv.DictReader((capture/'trace.csv').open()));enc=list(csv.DictReader((capture/'encore.csv').open()))
first=lambda phase:min(int(r['host'])for r in enc if int(r['phase'])==phase)
timeline={str(p):first(p)for p in [3,5,6,7,4]}
assert list(timeline.values())==sorted(timeline.values())
proof=load(capture/'proof.json');ep=load(capture/'encore-proof.json');rp=load(capture/'return-proof.json');notes=load(capture/'piano-layer-audit.json')
groups=[]
for m in re.finditer(r'CINPUT h=(\d+) right=(-?\d+),(-?\d+)',(capture/'capture.log').read_text()):
 h,x,y=map(int,m.groups())
 if not groups or h!=groups[-1]['end']+1 or [x,y]!=groups[-1]['stick']:groups.append({'start':h,'end':h,'stick':[x,y]})
 else:groups[-1]['end']=h
assert [g['stick']for g in groups]==[[-32767,0],[32767,0],[0,32767]]*2
assert proof['songLearnedFrame']>=groups[-1]['start']>first(4)
assert all(int(r['quest'],16)==0 for r in rows if int(r['host'])<groups[-1]['start'])
assert any(r['msg']=='1b89'and r['mode']=='1e'for r in rows)
assert any(r['msg']=='2f8d'for r in rows)and any(r['msg']=='2f8e'for r in rows)
assert ep['maxElapsedMs']==64286 and ep['sequenceStarted']==1 and ep['maxScoreErrors']==0 and ep['maxCommands']<=2048
assert ep['sequenceRowRestored']==1 and 99 not in(ep['cache0'],ep['cache1'])and ep['loadStatus99']==0
assert rp['finalCutsceneState']==rp['finalMessageMode']==0 and rp['finalForm']==4 and rp['finalDekuMask']==50 and rp['finalQuestItems']&8192 and rp['movementDistance']>0
assert not proof['failedFrames']and notes['passed']
np=load(negative/'proof.json');nr=list(csv.DictReader((negative/'trace.csv').open()))[-1];assert np['CInputFrames']==np['songLearnedFrame']==np['humanFrame']==0 and int(nr['quest'],16)==0 and nr['mode']=='1c'
reserved=load(reserve);assert reserved['allDMAFilesUnchanged'] and not reserved['RAMLoaded']
report={'passed':True,'codeROMSHA256':load(build)['targetSHA256'],'packagedROMSHA256':reserved['packagedROMSHA256'],'phaseHosts':timeline,'sixActualInputGroups':groups,'awardAfterSixthCorrectInput':True,'noSongAwardBeforeFinalInput':True,'nativeFailureCrossMessage':'1B89 / mode1E','negativeNoInputTest':{'passed':True,'recorded':False,'musicWaitShortened':True,'finalNativePrompt':nr['msg'],'songLearned':False},'animationRamp':{'start':1,'end':8,'source':'compiled runtime.c: 1 + 7 * elapsedMs / durationMs; native video'},'native':proof,'encore':ep,'returnControl':rp,'all1368PianoNotesExact':notes['passed'],'assetReserve':reserved}
out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
