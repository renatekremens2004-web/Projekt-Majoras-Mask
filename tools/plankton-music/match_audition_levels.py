"""Encode A/B at identical loudness, using linear gain with true-peak headroom."""
import argparse,concurrent.futures,json,math,subprocess
from pathlib import Path

def measure(path):
 r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-af','loudnorm=I=-18:TP=-1.3:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
 full=json.JSONDecoder().raw_decode(r.stderr[r.stderr.rfind('{'):])[0]
 return {k:v for k,v in full.items()if k.startswith('input_')}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('directory',type=Path);args=ap.parse_args();root=args.directory
 inputs=[root/f'Brundle-Labor-MM-Kraftvoll-{v}.wav'for v in ['A','B']]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:metrics=list(pool.map(measure,inputs))
 # Choose a common level achievable by both tracks using gain alone. Avoid
 # imposing dynamic compression to make one configuration appear punchier.
 target=math.floor(min([-16]+[float(m['input_i'])+(-1.3-float(m['input_tp']))-.3 for m in metrics])*10)/10
 reports={}
 for label,p,m in zip(['A','B'],inputs,metrics):
  gain=target-float(m['input_i']);out=root/f'Brundle-Labor-MM-Kraftvoll-{label}.mp3'
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-af',f'volume={gain}dB','-ar','44100','-c:a','libmp3lame','-b:a','192k',str(out)],check=True)
  final=measure(out);assert abs(float(final['input_i'])-target)<.3;assert float(final['input_tp'])<-.5
  subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
  reports[label]={'target_lufs':target,'input':m,'linear_gain_db':gain,'output':final,'eq_applied':False,'compression_applied':False,'source_duration_seconds':66}
 report={'matched_listening_level_lufs':target,'variants':reports}
 (root/'Abhoerlautstaerke.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
