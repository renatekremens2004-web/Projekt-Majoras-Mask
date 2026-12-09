"""Encode B2 at the published B's measured listening level, without EQ/limiting."""
import argparse,json,subprocess
from pathlib import Path
from match_audition_levels import measure
ap=argparse.ArgumentParser();ap.add_argument('wav',type=Path);ap.add_argument('reference_b',type=Path);ap.add_argument('mp3',type=Path);args=ap.parse_args()
reference=measure(args.reference_b);source=measure(args.wav);target=float(reference['input_i']);gain=target-float(source['input_i']);passes=[]
for attempt in range(3):
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(args.wav),'-af',f'volume={gain}dB','-ar','44100','-c:a','libmp3lame','-b:a','192k',str(args.mp3)],check=True)
 result=measure(args.mp3);passes.append({'gain_db':gain,'measured':result});error=target-float(result['input_i'])
 if abs(error)<=.05:break
 gain+=error
assert abs(float(result['input_i'])-target)<=.1
assert float(result['input_tp'])<-.5
subprocess.run(['ffmpeg','-v','error','-i',str(args.mp3),'-f','null','-'],check=True)
report={'reference_b':args.reference_b.name,'reference_loudness':reference,'b2_wav_loudness':source,'mp3_passes':passes,'matched_to_b_within_lu':abs(float(result['input_i'])-target),'full_mp3_decode_passed':True,'eq_applied':False,'compression_or_distortion_applied':False,'duration_seconds':66,'external_soundfont_audition':True,'emulator_recording':False}
args.mp3.with_suffix('.levels.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
