"""Synchronized day-three route into the existing Bombers passage."""
from pathlib import Path
from struct import pack
import json,math
clock=lambda h,m=0,s=0:round((h*3600+m*60+s)*65536/86400)
# Existing ramp, upper square, then the sloped open tunnel: no fake door.
route=[(1000,100,-650),(965,100,-810),(918,100,-911),(916,132,-1030),
 (916,169,-1165),(918,200,-1276),(945,200,-1420),(1043,200,-1537),
 (1222,200,-1622),(1330,200,-1730),(1380,200,-1793),(1480,200,-1793),
 (1530,175,-1793),(1600,140,-1793),(1700,90,-1793),(1960,80,-1793)]
raw=bytearray();paths=[]
for role in range(2):
 pp=list(route);pp[0]=(1000+70*role,100,-650)
 start=clock(14,role);end=[39845,39868][role];distance=[0]
 for a,b in zip(pp,pp[1:]):distance.append(distance[-1]+math.dist(a,b))
 records=[]
 for j,pt in enumerate(pp):
  t=round(start+(end-start)*distance[j]/distance[-1]);u=pp[min(j+1,len(pp)-1)];v=pp[max(j-1,0)]
  dx=u[0]-pt[0]if j<len(pp)-1 else pt[0]-v[0];dz=u[2]-pt[2]if j<len(pp)-1 else pt[2]-v[2]
  yaw=round(math.atan2(dx,dz)*32768/math.pi)&65535;records.append((t,yaw,*pt))
 raw.extend(bytes(-len(raw)%16));off=len(raw);raw.extend(pack('>I',len(records)))
 for t,yaw,x,y,z in records:raw.extend(pack('>HH3f',t,yaw,x,y,z))
 paths.append({'role':role,'offset':off,'waypoints':records})

interior=[[60, -480.0, 800], [60, -480, 440], [60, -480.0, 40], [250, -480.0, -150], [250, -480.0, -160], [240, -477.12, -170], [240, -470.94, -180], [230, -461.18, -190], [230, -455.0, -200], [210, -435.49, -220], [210, -429.3, -230], [200, -419.55, -240], [200, -413.36, -250], [190, -403.61, -260], [190, -397.42, -270], [180, -387.67, -280], [180, -381.48, -290], [170, -376.0, -300], [160, -376.0, -310], [150, -376.0, -310], [140, -375.08, -310], [-20, -272.36, -310], [-40, -272.0, -310], [-50, -272.0, -300], [-60, -267.53, -290], [-90, -241.49, -260], [-90, -235.68, -250], [-100, -226.97, -240], [-100, -221.39, -230], [-110, -212.68, -220], [-110, -207.1, -210], [-120, -198.39, -200], [-120, -192.81, -190], [-130, -184.1, -180], [-130, -172.95, -160], [-140, -168.0, -150], [-140, -168.0, -120], [-130, -163.66, -110], [-100, -142.28, -80], [-100, -132.98, -60], [-90, -129.0, -50], [-90, -129.0, -40], [-20, -129.0, 30], [140, -129.0, 30], [170, -129.0, 0], [170, -129.0, -10], [190, -129.0, -30], [190, -129.0, -40], [200, -129.0, -50], [200, -129.0, -60], [220, -129.0, -80], [220, -129.0, -90], [270, -129.0, -140], [270, -129.0, -160], [250, -129.0, -180], [240, -114.0, -190], [220, -114.0, -190], [210, -99.0, -190], [190, -99.0, -190], [180, -84.0, -200], [160, -84, -230], [100, -84, -260], [-20, -84, -230], [-25, -84, -180]]
cross=[]
for role in range(2):
 pp=list(interior)
 if role:pp[-1]=(-20,-84,-100)
 start=[39845,39868][role];end=clock(15,10,30*role);distance=[0]
 for a,b in zip(pp,pp[1:]):distance.append(distance[-1]+math.dist(a,b))
 records=[]
 for j,pt in enumerate(pp):
  t=round(start+(end-start)*distance[j]/distance[-1]);u=pp[min(j+1,len(pp)-1)];v=pp[max(j-1,0)]
  dx=u[0]-pt[0]if j<len(pp)-1 else pt[0]-v[0];dz=u[2]-pt[2]if j<len(pp)-1 else pt[2]-v[2]
  yaw=round(math.atan2(dx,dz)*32768/math.pi)&65535;records.append((t,yaw,*pt))
 raw.extend(bytes(-len(raw)%16));off=len(raw);raw.extend(pack('>I',len(records)))
 for t,yaw,x,y,z in records:raw.extend(pack('>HH3f',t,yaw,x,y,z))
 paths.append({'role':role,'offset':off,'waypoints':records});cross.append(records[1][0])
root=Path(__file__).resolve().parent
(root/'routes-day3.bin').write_bytes(raw);(root/'routes-day3.json').write_text(json.dumps(paths,indent=2))
(root/'schedule_day3.h').write_text('#define ASTRO_ENTRY0 '+str(cross[0])+'\n#define ASTRO_ENTRY1 '+str(cross[1])+'\n')
print('Observatory boundary times:',cross)
