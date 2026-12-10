from pathlib import Path
import re
import argparse
ap=argparse.ArgumentParser();ap.add_argument('source_mml',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();s=args.source_mml.read_text();s=re.sub(r'\bsvol 80\b','svol 62',s);config={0:(0,.65,20),2:(15,.82,35),3:(10,.70,32),4:(11,.66,30),9:(127,.44,12)}
chunks=re.split(r'(?m)(?=^\w+:)',s)
for i,chunk in enumerate(chunks):
 m=re.match(r'tsec0_chn(\d+)',chunk)
 if not m:continue
 ch=int(m[1]);pg,gain,rev=config[ch]
 chunk=re.sub(r'\binstr \d+',f'instr {pg}',chunk);chunk=re.sub(r'\bcvol (\d+)',lambda x:'cvol '+str(max(0,min(110,round(int(x[1])*gain)))),chunk);chunk=re.sub(r'\breverb -?\d+',f'reverb {rev}',chunk);chunk=re.sub(r'\bnotepriority \d+',f'notepriority {3 if ch==2 else 2}',chunk)
 if ch==9:
  if re.match(r'tsec0_chn9:\n',chunk):chunk=chunk.replace('tsec0_chn9:\n','tsec0_chn9:\n    bank 1\n',1)
  chunk=re.sub(r'(?m)^(\s*note(?:dv|vg|dvg)? )(?P<p>\d+)',lambda x:x[1]+str({15:10,17:20}.get(int(x['p']),int(x['p']))),chunk)
 chunks[i]=chunk
args.output.write_text(''.join(chunks).rstrip()+'\n')
