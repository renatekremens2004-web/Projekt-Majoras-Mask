"""One clock-based itinerary; no flags, quest changes or transit actors."""
import json, math, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'joko-klaas'))
import romio
from helpers import polygon_floor
romio.DMA_OFFSET=0x1a8d0
SCENES={0x2d:1331,0x29:1319,0x6c:1531,0x6f:1537,0x6e:1535,0x6d:1533,0x4d:1430,0x48:1387,0x33:1343,0x13:1186}
def tick(h):return round(h*65536/24)
def build(rom):
 floors={sc:polygon_floor(rom.read(ss))for sc,ss in SCENES.items()}
 phases=[]
 def add(day,sc,start,end,dialogue,pts,yaw=0,look=False,door=False):
  points=[]
  # Resolve the original collision floors, including every stair tread.
  for x,y,z in pts:
   yy=floors[sc](x,y,z)
   assert abs(yy-y)<55,(hex(sc),(x,y,z),yy)
   points.append([x,round(yy,3),z])
  phases.append(dict(day=day,scene=sc,start=tick(start),end=tick(end),dialogue=dialogue,
    points=points,yaw=round(yaw*65536/360)&65535,flags=(1 if look else 0)|(2 if door else 0),room=-1 if sc==0x29 else 0))
 def stay(d,s,a,b,l,p,yaw=0,look=False):add(d,s,a,b,l,[p],yaw,look)
 def go(d,s,a,b,pts,door=False):add(d,s,a,b,'W',pts,door=door)
 def journey(day,start,end,legs):
  lengths=[sum(math.dist(a,b)for a,b in zip(points,points[1:]))for scene,points,door in legs]
  total=sum(lengths);elapsed=0
  for (scene,points,door),length in zip(legs,lengths):
   a=start+(end-start)*elapsed/total;elapsed+=length
   go(day,scene,a,start+(end-start)*elapsed/total,points,door)
 T=(3665,254,1565)
 # Approach on the original exterior spawn's side of the door. The direct
 # southern diagonal intersects the observatory wall.
 FIELD=[T,(3710,254,1500),(3758,254,1392),(3815,254,1416),(3830,254,1423),(3840,279,1427),(3891,279,1449),(3915,279,1460)]
 original=json.loads((HERE.parent/'joko-klaas/routes-day3.json').read_text())
 full=[p[2:]for p in original[2]['waypoints']]
 # An unobstructed spot beside, rather than in front of, the astronomer.
 TOP=(30,-84,-260)
 full=full[:-2]+[TOP]
 start=next(i for i,p in enumerate(full)if p==[-20,-129.0,30])
 DOOR=(-7,-129,237)
 interior=[DOOR,(-7,-129,160),(-20,-129,30)]+full[start+1:]
 LADDER=full
 town=[p[2:]for p in original[0]['waypoints']]
 # Pass beside the guard, never altering his password or access flags.
 town=[tuple(p)for p in town]
 southlink=[(1000,100,-650),(900,100,-100),(719,100,214),(534,50,240)]
 ES=list(reversed(town))+southlink[1:]
 PLAZA=(100,0,320)
 SE=[(534,50,240),(335,0,240),PLAZA]
 NORTH=[(1960,80,-1793),(1700,90,-1793),(1530,175,-1793),(1480,200,-1793),(1380,200,-1793),(1222,200,-1784),(920,200,-1784),(680,200,-1784)]
 NG=[(720,200,-1784),(570,195,-1785),(460,189,-1795),(-65,235,-2065),(-145,239,-2145),(-425,192,-2445),(-425,200,-2520),(-470,200,-2565),(-470,200,-2670)]
 # Ordinary gate guards stay in place; leave them enough shoulder clearance.
 EG=[(1660,60,-710),(1520,60,-750),(1320,60,-750),(1000,100,-650)]+southlink[1:]
 BE=list(reversed(town))+[(1320,60,-750),(1520,60,-750),(1640,60,-710)]
 WV=[(-2290,200,-1084),(-2190,200,-1135),(-2030,200,-1135),(-1880,200,-1084),(-1780,200,-890),(-1780,192,-725),(-1675,129,-490),(-1635,105,-450),(-1545,103,-360),(-1490,72,-305),(-1175,0,-210),(-930,0,-100)]
 WS=[(-900,0,-100),(-545,0,40),PLAZA]+list(reversed(SE[:-1]))
 # Day 1.
 stay(1,0x2d,6,11.75,'A',T,245,True)
 journey(1,11.75,12,[(0x2d,FIELD,True),(0x29,interior,True)])
 stay(1,0x29,12,17.5,'B',TOP,75)
 journey(1,17.5,18,[(0x29,list(reversed(LADDER)),False),(0x6c,ES,False),(0x6f,SE,False)])
 stay(1,0x6f,18,22,'C',PLAZA,204,True)
 # Enter at the ladder, ascend only to the exterior-door landing.
 down=full[:start+1]+[(-7,-129,160),DOOR]
 journey(1,22,22.5,[(0x6f,list(reversed(SE)),False),(0x6c,list(reversed(ES)),False),(0x29,down,True),(0x2d,list(reversed(FIELD)),True)])
 stay(1,0x2d,22.5,30,'B',T,245,True)
 # Day 2.
 stay(2,0x2d,6,7.5,'D',T,245,True)
 journey(2,7.5,8,[(0x2d,FIELD,True),(0x29,list(reversed(down)),True),(0x6c,NORTH,False),(0x6e,NG,False)])
 gv=[(-1790,160,760),(-1644,160,611),(-1460,160,570)]
 for sc in [0x4d,0x48]:
  go(2,sc,10,10.25,gv);stay(2,sc,10.25,13,'E',gv[-1],45)
  go(2,sc,13,13.25,list(reversed(gv)))
 zh=[(-1150,178,1030),(-1000,158,900),(-900,104,800),(-800,51,700),(-700,37,750),(-600,24,800),(-500,0,800),(-450,0,800)]
 go(2,0x33,16.5,16.58,zh);stay(2,0x33,16.58,20,'F',zh[-1],150)
 go(2,0x33,20,20.25,list(reversed(zh)))
 journey(2,23,23.5,[(0x6d,WV,False),(0x6f,WS,False),(0x6c,list(reversed(ES)),False),(0x29,down,True),(0x2d,list(reversed(FIELD)),True)])
 stay(2,0x2d,23.5,30,'G',T,245,True)
 # Day 3.
 journey(3,6,6.5,[(0x2d,FIELD,True),(0x29,list(reversed(down)),True),(0x6c,BE,False)])
 ik=[(-1250,600,1000),(-1180,600,900),(-1080,600,750)]
 go(3,0x13,9,9.25,ik);stay(3,0x13,9.25,14,'H',ik[-1],100)
 go(3,0x13,14,14.25,list(reversed(ik)))
 journey(3,17.5,18,[(0x6c,EG,False),(0x6f,SE,False)])
 stay(3,0x6f,18,24,'I',PLAZA,204,True);stay(3,0x6f,24,30,'J',PLAZA,204,True)
 # Header: 32 bytes; route: count + (time32,yaw16,pad16,xyz floats).
 records=bytearray(len(phases)*32);paths=bytearray();out=[]
 for k,p in enumerate(phases):
  pts=p['points'];dist=[math.dist(a,b)for a,b in zip(pts,pts[1:])];total=sum(dist);acc=0;ws=[]
  for j,pt in enumerate(pts):
   t=round(p['start']+(p['end']-p['start'])*acc/total)if total else p['start']
   yaw=round(math.atan2(pts[j+1][0]-pt[0],pts[j+1][2]-pt[2])*65536/(2*math.pi))&65535 if j+1<len(pts)else p['yaw']
   ws.append([t,yaw,*pt]);acc+=dist[j]if j<len(dist)else 0
  off=len(records)+len(paths)
  paths+=struct.pack('>I',len(ws))+b''.join(struct.pack('>IHH3f',t,y,0,x,yy,z)for t,y,x,yy,z in ws)
  struct.pack_into('>BBbBIIHHI3I',records,k*32,p['day'],p['scene'],p['room'],p['flags'],p['start'],p['end'],ord(p['dialogue']),len(ws),off,0,0,0)
  p['waypoints']=ws;out.append(p)
 return records+paths,out
if __name__=='__main__':
 r=romio.Rom(Path(sys.argv[1]).read_bytes());data,report=build(r)
 (HERE/'schedule.bin').write_bytes(data);(HERE/'schedule.json').write_text(json.dumps(report,indent=2));print(len(report),'phases',len(data),'bytes')
