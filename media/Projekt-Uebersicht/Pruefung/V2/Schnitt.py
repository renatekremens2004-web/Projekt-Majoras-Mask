from pathlib import Path
import subprocess,json,hashlib,concurrent.futures,shutil
R=Path('/tmp/overview-v2');W=R/'edit';W.mkdir(exist_ok=True);O=Path('/tmp/jabu-video-download/media/Projekt-Uebersicht');M=R/'mux'
# No generated intro/outro, title card, overlay, freeze frame, or silent spacer.
chapters=[('Tiefenkammer: Brunnen, Kampf und Ablauf',[('island-play',0,103,None)]),('Alle neuen Riesenspinnen',[('swamp-entry',3,32,'swamp'),('spider-11',0,10,11),('early-17',4,7,17),('spider-final-20',1,8,20),('walk-18',0,8,18),('spider-15',1.2,10,15),('early-16',6,10,16),('walk-19',0,12,19),('walk-26',0,8,26)]),('Eule und Gekko',[('frog-complete',0,38,None)]),('Krabbenburger und Eispfeile',[('burger',0,68,None)]),('Bernd das Brot',[('bernd-ground',0,12,None)]),('Raab und Jabus drei Kammern',[('raab',0,67,None)])]
codec=['-c:v','libx264','-preset','fast','-crf','21','-threads','2','-profile:v','baseline','-level','3.1','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-ac','2','-movflags','+faststart'];jobs=[];sequence=[];entries=[];time=0
for j,(title,clips)in enumerate(chapters,1):
 start=time;sources=[]
 for k,(name,seek,length,spider)in enumerate(clips):
  src=M/(name+'.mkv');dst=W/f'{j:02}-{k:02}.mp4'
  if not src.exists():
   # The final small-spider take is recorded independently. Wait is handled
   # outside this script so its source must be complete before this invocation.
   raise FileNotFoundError(src)
  sources.append({'rawTake':name,'startSeconds':seek,'durationSeconds':length,'newSpiderFlag':spider,'videoSHA256':hashlib.sha256((R/name/('video.mp4' if(R/name/'video.mp4').exists()else'native.mp4')).read_bytes()).hexdigest()})
  cmd=['ffmpeg','-v','error','-y','-ss',str(seek),'-i',str(src),'-t',str(length),'-vf','scale=960:720:flags=lanczos,setsar=1,fps=30','-af',f'aresample=48000:async=1:first_pts=0,afade=t=in:st=0:d=0.01,afade=t=out:st={length-.01}:d=0.01',*codec,str(dst)];jobs.append((dst.name,cmd));sequence.append(dst);time+=length
 entries.append(dict(title=title,startSeconds=round(start,3),endSeconds=round(time,3),clips=sources))
def render(job):
 name,cmd=job
 if Path(cmd[-1]).exists():return
 subprocess.run(cmd,check=True);print(name,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(render,jobs))
manifest=W/'concat.txt';manifest.write_text(''.join(f"file '{p}'\n"for p in sequence));meta=W/'chapters.ffmeta';meta.write_text(';FFMETADATA1\n'+''.join(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(e['startSeconds']*1000)}\nEND={round(e['endSeconds']*1000)}\ntitle={e['title']}\n"for e in entries))
target=O/'Sechs-Szenen-Neuaufnahme-V2-720p.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(meta),'-map','0:v:0','-map','0:a:0','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(target)],check=True)
subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True)
m=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',str(target)]));v=next(s for s in m['streams']if s['codec_type']=='video');a=next(s for s in m['streams']if s['codec_type']=='audio');assert v['width']==960 and v['height']==720 and v['pix_fmt']=='yuv420p'and v['profile']=='Constrained Baseline'and v['r_frame_rate']=='30/1';assert a['codec_name']=='aac'and a['profile']=='LC'and len(m['chapters'])==6
assert target.stat().st_size<100_000_000
report={'file':target.name,'seconds':float(m['format']['duration']),'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'format':'960x720, 4:3, H264 Constrained Baseline, yuv420p, 30fps, AAC-LC stereo 48kHz, faststart','completeDecodePassed':True,'allFootageNewlyRecordedForThisRevision':True,'archiveFootageUsed':False,'editorAddedTitles':False,'editorAddedPauses':False,'allEightCoastFlags':[11,15,16,17,18,19,20,26],'swampGiantIncluded':True,'camera':'Normal engine camera, ordinary C/Z controller commands, and actual production cutscene cameras. No external camera/view memory edits.','startpoints':'Prepared scene/room positions and inventory/progress; Gekko resumes a same-session state recorded for this revision before the interruption. The well segment is a continuous take through the real entrance, fall and fight.','audio':'Only native core PCM with clock/latency alignment and 10ms anti-click edge fades. No added score, EQ or loudness normalization.','chapters':entries}
(O/'Szenen-V2.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'seconds':report['seconds'],'bytes':report['bytes'],'chapters':[(e['title'],e['startSeconds'])for e in entries]},ensure_ascii=False))
