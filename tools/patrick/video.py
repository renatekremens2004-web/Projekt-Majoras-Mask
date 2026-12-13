"""Encode native PCM/gameplay as a browser-compatible, clearly labelled overview."""
from pathlib import Path
import subprocess,json,re,sys
root=Path('/tmp/patrick');out=root/'overview';out.mkdir(exist_ok=True)
clips=[('current-intro',1,'Patrick wartet auf Thaddäus'),('release-whirl',2,'Patrick am Strudel'),('release-chest',4,'Krabbenburger und Eispfeile'),('release-landing',8,'Vor dem Bossabstieg'),('qa-exit',16,'Die gemeinsame Rückkehr'),('release-shore',4,'Robert Habeck am Strand'),('release-owl',8,'Robert Habeck und der Schleim')]
codec=['-c:v','libx264','-profile:v','baseline','-level:v','3.1','-pix_fmt','yuv420p','-preset','fast','-crf','20','-threads','2','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart']
report=[]
def card(text,name,duration):
 txt=out/(name+'.txt');txt.write_text(text);target=out/(name+'.mp4')
 if not target.exists():subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=0x141820:s=960x720:r=30','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-vf',f'drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile={txt}:fontcolor=white:fontsize=32:line_spacing=18:x=(w-text_w)/2:y=(h-text_h)/2','-t',str(duration),*codec,str(target)],check=True)
 return target
files=[card('Patrick und Robert Habeck\nNative Spieltests · 720p\n\nSchnitte zwischen den Schauplätzen','00-intro',3)]
for j,(name,bit,title)in enumerate(clips,1):
 r=root/name;dest=out/f'{j:02}-gameplay.mp4'
 rows=[]
 for line in(r/'probe.log').read_text().splitlines():
  m=re.search(r'STATE f=(\d+).*flags=([0-9a-f]+)/([0-9a-f]+)',line)
  if m:rows.append(tuple(int(s,10 if i==0 else 16)for i,s in enumerate(m.groups())))
 first=rows[0][0];done=next(f for f,a,b in rows if(b if 'shore'in name or'owl'in name else a)&bit)
 duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(r/'native.mp4')]))
 length=min(duration,(done-first)/50+2)
 if not dest.exists():subprocess.run(['ffmpeg','-v','error','-y','-i',str(r/'native.mp4'),'-f','s16le','-ar','44100','-ac','2','-i',str(r/'audio.raw'),'-map','0:v:0','-map','1:a:0','-vf','fps=30','-af','atempo=1.002331771022579,atrim=start=0.107959726062756,asetpts=PTS-STARTPTS,apad','-t',str(length),*codec,str(dest)],check=True)
 files.extend([card(title,f'{j:02}-title',1.2),dest]);report.append({'capture':name,'title':title,'seconds':length,'nativeAudio':True,'nativeSceneContinuous':True})
 print(name,length,flush=True)
manifest=out/'concat.txt';manifest.write_text(''.join(f"file '{p}'\n"for p in files))
final=Path(sys.argv[1])if len(sys.argv)>1 else out/'Patrick-und-Habeck-720p.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart',str(final)],check=True)
subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(final)]));video=next(s for s in meta['streams']if s['codec_type']=='video');audio=next(s for s in meta['streams']if s['codec_type']=='audio');assert video['profile']=='Constrained Baseline'and video['pix_fmt']=='yuv420p'and video['height']==720 and video['r_frame_rate']=='30/1';assert audio['codec_name']=='aac'and audio['profile']=='LC'
(out/'video.json').write_text(json.dumps({'clips':report,'format':'H264 Constrained Baseline, yuv420p, 30 fps, AAC-LC, faststart','audio':'native core PCM, capture-rate and fixed latency alignment only','sceneSetups':'isolated fixtures; one native hit is staged to reach the Gekko interruption; no complete dungeon traversal is claimed','seconds':float(meta['format']['duration']),'bytes':int(meta['format']['size']),'fullDecodePassed':True},indent=2,ensure_ascii=False))
