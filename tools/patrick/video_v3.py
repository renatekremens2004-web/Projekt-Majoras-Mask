"""Join continuous native Patrick and owl tests; cuts only between test starts."""
from pathlib import Path
import sys,subprocess,re,json
root,out=map(Path,sys.argv[1:]);out.parent.mkdir(parents=True,exist_ok=True);work=root/'overview';work.mkdir(exist_ok=True)
codec=['-c:v','libx264','-profile:v','baseline','-level:v','3.1','-pix_fmt','yuv420p','-preset','fast','-crf','20','-threads','2','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart']
manifest=json.loads((root/'video-captures.json').read_text());files=[];report=[]
for j,case in enumerate(manifest):
 p=Path(case['capture']);text=work/f'{j}-title.txt';text.write_text(case['title']);card=work/f'{j}-card.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=0x141820:s=960x720:r=30','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-vf',f'drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile={text}:fontcolor=white:fontsize=31:line_spacing=18:x=(w-text_w)/2:y=(h-text_h)/2','-t','1.5',*codec,str(card)],check=True)
 rows=[]
 for l in(p/'probe.log').read_text().splitlines():
  m=re.search(r'STATE f=(\d+).*flags=([0-9a-f]+)/([0-9a-f]+)',l)
  if m:rows.append(tuple(int(s,10 if i==0 else 16)for i,s in enumerate(m.groups())))
 first=rows[0][0];done=next(f for f,a,b in rows if(b if case['owl']else a)&case['bit']);length=(done-first)/50+2
 dest=work/f'{j}-native.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(p/'native.mp4'),'-f','s16le','-ar','44100','-ac','2','-i',str(p/'audio.raw'),'-map','0:v:0','-map','1:a:0','-vf','fps=30','-af','atempo=1.002331771022579,atrim=start=0.107959726062756,asetpts=PTS-STARTPTS,apad','-t',str(length),*codec,str(dest)],check=True)
 files.extend([card,dest]);report.append(dict(title=case['title'],capture=str(p),seconds=length,nativePCM=True,continuousWithinScene=True))
concat=work/'concat.txt';concat.write_text(''.join(f"file '{p}'\n"for p in files))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(out)],check=True)
subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]));v=next(s for s in meta['streams']if s['codec_type']=='video');a=next(s for s in meta['streams']if s['codec_type']=='audio');assert v['profile']=='Constrained Baseline'and v['height']==720 and v['pix_fmt']=='yuv420p'and v['r_frame_rate']=='30/1';assert a['codec_name']=='aac'and a['profile']=='LC'
(work/'video.json').write_text(json.dumps(dict(clips=report,seconds=meta['format']['duration'],bytes=meta['format']['size'],fullDecodePassed=True,format='H264 Constrained Baseline, 960x720, 30 fps, yuv420p, AAC-LC, faststart',setups='Three isolated native scene starts; one native hit stages the Gekko encounter. No complete dungeon traversal claimed; no speedup or external replacement audio.'),indent=2)+'\n')
