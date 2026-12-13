"""Continuous native scenes, with labelled cuts between isolated test starts."""
from pathlib import Path
import subprocess,json,re,sys
root=Path('/tmp/patrick-v2');out=root/'overview-v2';out.mkdir(exist_ok=True)
clips=[('v2-intro',1,'Patrick: flüssigerer Abgang',0),('release-whirl',2,'Bananenschale, Abstand und Schrei',0),('v2-arrow',4,'Krabbenburger und Eispfeile',0),('v2-boss',8,'Das Loch im Gyorg-Raum',0),('exit-fixed',16,'Der geteilte Teleporter',0),('shore-once',4,'Habeck: Abflug am Strand',1),('owl-once',8,'Eulenmusik und Gekkos Angriff',1),('release-zora-day',0,'Thaddäus bei Tag',0),('release-zora-night',0,'Thaddäus bei Nacht',0),('release-deku-day',0,'Knofensa-Link bei Tag',0),('release-deku-night',0,'Knofensa-Link bei Nacht',0)]
codec=['-c:v','libx264','-profile:v','baseline','-level:v','3.1','-pix_fmt','yuv420p','-preset','fast','-crf','20','-threads','2','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart'];report=[]
def card(text,name,duration):
 txt=out/(name+'.txt');txt.write_text(text);target=out/(name+'.mp4')
 if not target.exists():subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=0x141820:s=960x720:r=30','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-vf',f'drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile={txt}:fontcolor=white:fontsize=31:line_spacing=18:x=(w-text_w)/2:y=(h-text_h)/2','-t',str(duration),*codec,str(target)],check=True)
 return target
files=[card('Patrick und Habeck · Überarbeitung\nNative Spieltests · 720p\n\nSchnitte zwischen den Schauplätzen','00-intro',3)]
for j,(name,bit,title,owl)in enumerate(clips,1):
 r=root/name;dest=out/f'{j:02}-gameplay.mp4';rows=[]
 for line in(r/'probe.log').read_text().splitlines():
  m=re.search(r'STATE f=(\d+).*flags=([0-9a-f]+)/([0-9a-f]+)',line)
  if m:rows.append(tuple(int(s,10 if i==0 else 16)for i,s in enumerate(m.groups())))
 first=rows[0][0];duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(r/'native.mp4')]))
 if bit:
  done=next(f for f,a,b in rows if(b if owl else a)&bit);length=min(duration,(done-first)/50+(12 if 'boss'in name else 2));start=0
 else:start=2;length=4
 if not dest.exists():subprocess.run(['ffmpeg','-v','error','-y','-i',str(r/'native.mp4'),'-f','s16le','-ar','44100','-ac','2','-i',str(r/'audio.raw'),'-map','0:v:0','-map','1:a:0','-vf','fps=30','-af','atempo=1.002331771022579,atrim=start=0.107959726062756,asetpts=PTS-STARTPTS,apad','-ss',str(start),'-t',str(length),*codec,str(dest)],check=True)
 files.extend([card(title,f'{j:02}-title',1.2),dest]);report.append(dict(capture=name,title=title,seconds=length,nativeAudio=True,nativeSceneContinuous=True,lightingFixture=not bool(bit)));print(name,length,flush=True)
manifest=out/'concat.txt';manifest.write_text(''.join(f"file '{p}'\n"for p in files));final=Path(sys.argv[1])
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart',str(final)],check=True)
subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(final)]));v=next(s for s in meta['streams']if s['codec_type']=='video');a=next(s for s in meta['streams']if s['codec_type']=='audio');assert v['profile']=='Constrained Baseline'and v['pix_fmt']=='yuv420p'and v['height']==720 and v['r_frame_rate']=='30/1';assert a['codec_name']=='aac'and a['profile']=='LC'
(out/'video.json').write_text(json.dumps(dict(clips=report,format='H264 Constrained Baseline, yuv420p, 30 fps, AAC-LC, faststart',audio='Native core PCM, including the uploaded scream played inside the ROM; capture-rate and fixed latency alignment only.',sceneSetups='Isolated fixtures; one native hit is staged for Gekko. Lighting comparisons use separate native day/night starts. No complete dungeon traversal is claimed.',seconds=float(meta['format']['duration']),bytes=int(meta['format']['size']),fullDecodePassed=True),indent=2,ensure_ascii=False)+'\n')
