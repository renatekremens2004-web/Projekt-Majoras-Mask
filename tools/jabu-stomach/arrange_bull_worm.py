from pathlib import Path
import re
import sys
p=Path(sys.argv[1]);s=(p/'Bull-Worm-Source.mus').read_text();s=s.replace('tempo 89','tempo 90');s=re.sub(r'loopEnd:\n.*?disablechan', '    jump loopStart\n    disablechan',s, count=1,flags=re.S)
config={0:(2,.85),1:(13,.95),2:(3,.9),3:(127,.4),4:(11,.78),5:(10,.82),6:(8,.72),7:(7,1),8:(127,.65)}
chunks=re.split(r'(?m)(?=^\w+:)',s)
for i,c in enumerate(chunks):
 m=re.match(r'(?:loopStart_chn|_chn)(\d+)',c)
 if not m:continue
 ch=int(m[1]);pg,gain=config[ch];c=re.sub(r'\binstr \d+',f'instr {pg}',c);c=re.sub(r'\bcvol (\d+)',lambda x:'cvol '+str(min(127,round(int(x[1])*gain))),c)
 if ch in(3,8):
  if re.match(r'loopStart_chn\d+:\n',c):c=c.replace(':\n',':\n    bank 1\n',1)
  c=re.sub(r'(?m)^(\s*note(?:dv|vg|dvg)? )(\d+)',lambda x:x[1]+str(23 if ch==3 else {39:10,40:20,41:23}.get(int(x[2]),int(x[2]))),c)
 chunks[i]=c
(p/'Bull-Worm-MM.mus').write_text(''.join(chunks))
