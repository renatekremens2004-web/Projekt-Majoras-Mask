from pathlib import Path
from struct import pack
import json,math,shutil
clock=lambda h,m=0,s=0:round((h*3600+m*60+s)*65536/86400)
route=[(-440,0,350),(-400,0,438),(-266,0,459),(-94,0,384),(23,0,348),(200,0,269),(348,0,255),(532,50,246),(719,100,214),(856,100,-27),(797,100,-250),(696,100,-328),(687,100,-437),(680,100,-542),(678,100,-639),(673,100,-732),(672,100,-795),(672,100,-913)]
paths=[];raw=bytearray()
for region in ['south','east','hotel']:
 for role in range(2):
  pp=list(route)if region!='hotel'else[(183,0,322),(183,0,285),(170,0,260),(200 if role else 130,0,230)]
  if region!='hotel':pp[0]=(-370 if role else -440,0,350)
  a=clock(10,30+role)if region!='hotel'else clock(11,59,30*role)
  b=clock(11,59,30*role)if region!='hotel'else clock(12)
  lengths=[0]
  for v,w in zip(pp,pp[1:]):lengths.append(lengths[-1]+math.dist(v,w))
  records=[]
  for j,point in enumerate(pp):
   t=round(a+(b-a)*lengths[j]/lengths[-1]);u=pp[min(j+1,len(pp)-1)];prev=pp[max(j-1,0)];dx=(u[0]-point[0])if j+1<len(pp)else(point[0]-prev[0]);dz=(u[2]-point[2])if j+1<len(pp)else(point[2]-prev[2]);yaw=round(math.atan2(dx,dz)*32768/math.pi)&65535
   records.append((t,yaw,*point))
  raw.extend(bytes(-len(raw)%16));offset=len(raw);raw.extend(pack('>I',len(records)))
  for t,yaw,x,y,z in records:raw.extend(pack('>HH3f',t,yaw,x,y,z))
  paths.append({'region':region,'role':role,'offset':offset,'waypoints':records})
base=Path(__file__).resolve().parent
(base/'routes.bin').write_bytes(raw)
(base/'routes.json').write_text(json.dumps(paths,indent=2))
print('South visibility boundary:',[p['waypoints'][9][0]for p in paths[:2]])
