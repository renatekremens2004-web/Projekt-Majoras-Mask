"""Verify native movement, music restoration, rewards and lighting captures."""
from pathlib import Path
from struct import unpack_from as u
import sys,json,re,math
from PIL import Image,ImageStat
root,out=map(Path,sys.argv[1:]);results={};cases={'v2-intro':(1,0),'release-whirl':(2,0),'v2-arrow':(4,0),'v2-boss':(8,0),'exit-fixed':(16,0),'shore-once':(4,1),'owl-once':(8,1),'release-owned':(4,0)}
for name,(bit,owl)in cases.items():
 p=root/name;log=(p/'probe.log').read_text();ram=(p/'ram.bin').read_bytes();r8=lambda a:ram[(a&0x7fffff)^3];r16=lambda a:r8(a)*256+r8(a+1);r32=lambda a:u('<I',ram,a&0x7fffff)[0]
 states=re.findall(r'STATE f=\d+.*flags=([0-9a-f]+)/([0-9a-f]+)',log);assert states and int(states[-1][owl],16)&bit,(name,'incomplete')
 memory=[int(v)for v in re.search(r'MEMORY samples=(\d+) minFree=(\d+) minLargest=(\d+) arenaFailures=(\d+) objectOverflowFrames=(\d+) maxObjectsBytes=(\d+) objectCapacity=(\d+)',log).groups()];assert memory[0]>=3 and memory[3:5]==[0,0]and memory[5]<=memory[6]
 play=int(re.findall(r'BOOT f=\d+ p=([0-9a-f]+) scene=[0-9a-f]+ room=\d+ stage=2',log)[-1],16);player=r32(play+0x1ccc)
 result=dict(memory=dict(zip(('samples','minArenaFree','minArenaLargest','arenaFailures','objectOverflowFrames','maxObjectsBytes','objectCapacity'),memory)),playerCutsceneAction=r8(player+0x394),activeCamera=r16(play+0x810),BGMEnabled=bool(r8(0x801fc910)&128),BGMSequence=r8(0x801fc914),fanfareEnabled=bool(r8(0x801fca70)&128))
 if name!='v2-boss':assert result['playerCutsceneAction']==0 and result['activeCamera']==0,(name,result)
 assert result['BGMEnabled'],(name,'BGM did not return')
 if name=='owl-once':assert 'fanfare=45'in log and result['BGMSequence']==0x38 and not result['fanfareEnabled'];result['nativeOwlFanfareConfirmed']=True
 if name=='shore-once':
  rows=re.findall(r'OWL f=(\d+) role=5 phase=2 timer=(\d+) bird=[0-9a-f]+ xyz=([-0-9.]+),([-0-9.]+),([-0-9.]+) yaw=(-?\d+)',log);alignment=[]
  for a,b in zip(rows,rows[1:]):
   if int(a[1])<35:continue
   dx=float(b[2])-float(a[2]);dz=float(b[4])-float(a[4]);v=math.hypot(dx,dz);angle=int(b[5])*math.pi/32768
   if v:alignment.append((dx*math.sin(angle)+dz*math.cos(angle))/v)
  assert alignment and min(alignment)>.99;result['minForwardFlightAlignment']=min(alignment)
 if name=='release-whirl':
  m=re.search(r'STATE f=\d+.*pos=([-0-9.]+),([-0-9.]+),([-0-9.]+).*state=1',log);distance=math.hypot(float(m[1])+80,float(m[3])-640);assert distance>140;result['playerPatrickDistanceAtConversation']=distance
 result['passed']=True;results[name]=result
lighting={}
for form in('zora','deku'):
 values=[]
 for time in('day','night'):
  p=root/f'release-{form}-{time}';im=Image.open(p/'shot-100.ppm');values.append(ImageStat.Stat(im.crop((465,340,490,365))).mean)
 lighting[form]=dict(dayRGB=values[0],nightRGB=values[1]);assert sum(values[1])<sum(values[0])*.95,(form,values)
results['lighting']=lighting
out.write_text(json.dumps(results,indent=2)+'\n');print('Native scene, flight, spacing, audio and day/night lighting checks passed.')
