"""Encode a native capture with synchronized game audio and verify the MP4 ZIP."""
from pathlib import Path
import sys,json,hashlib,subprocess,zipfile,re,shutil
ROOT=Path(__file__).resolve().parents[2];capture=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
log=(capture/'native.log').read_text();assert 'stage=3 script=120' in log
states=[]
for m in re.finditer(r'TELEPOD f=(\d+).*?stage=(\d+).*?pl=([-.\d]+) ([-.\d]+) ([-.\d]+) time=([\da-f]+)',log):states.append((int(m[1]),int(m[2]),float(m[3]),float(m[5]),int(m[6],16)))
land=next(s for s in states if s[1]==3)
assert any(s[0]>land[0]and abs(s[3]-land[3])>60 and s[4]>land[4]for s in states)
stem=sys.argv[3]if len(sys.argv)>3 else 'Telepod-Kuriositaetenladen'
dst=out/(stem+'.mp4')
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(capture/'record.mp4'),'-ss','1','-f','s16le','-ar','44100','-ac','2','-i',str(capture/'capture.raw'),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','fast','-crf','16','-threads','1','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',str(dst)],check=True)
subprocess.run(['ffmpeg','-v','error','-i',str(dst),'-f','null','-'],check=True)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate:format=duration','-of','json',str(dst)]));assert info['streams'][0]['width']==1280 and info['streams'][0]['height']==960 and any(s['codec_name']=='aac'for s in info['streams'])
zp=ROOT/'media'/(stem+'-MP4.zip')
with zipfile.ZipFile(zp,'w',zipfile.ZIP_STORED)as z:
 z.write(dst,dst.name);z.writestr('LIESMICH.txt','Telepod im Kuriositätenladen\n\nMP4: 1280 x 960, PAL, Spielton.\nEchte Emulatoraufnahme mit normalen Spielkameras und Controller-Eingaben.\nAnfangsort, Zeit und Inventar wurden als Testbedingungen gesetzt.\nAnnäherung, Ansehen, Türbewegung, Fall und anschließender Gang zur Tür.\nDie Kamera wird nicht frei verschoben.\n')
with zipfile.ZipFile(zp)as z:assert z.testzip()is None
(ROOT/'tools/telepod/media-check.json').write_text(json.dumps({'file':dst.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'probe':info,'nativeMovementAfterLanding':True},indent=2)+'\n')
(ROOT/'tools/telepod/native-capture.log').write_text('\n'.join(l.rstrip()for l in log.splitlines())+'\n')
if stem!='Telepod-Kuriositaetenladen':shutil.copyfile(zp,ROOT/'media/Telepod-Kuriositaetenladen-MP4.zip')
paths=sorted((ROOT/'media').glob('Telepod-*.zip'))+sorted((ROOT/'patches').glob('Telepod-*.bps'))
(ROOT/'docs/Telepod-SHA256.txt').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(ROOT))+'\n'for p in paths))
print('PASS native player movement after landing, full MP4 decode, 1280x960 video, AAC audio, ZIP CRC:',zp.stat().st_size)
