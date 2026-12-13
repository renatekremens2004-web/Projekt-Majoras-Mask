from pathlib import Path
import sys,struct,json,math
T=Path('/tmp/jabu-video-download/tools');sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')];from build_native import Builder,headers,write_scene,romio
from reader import place
R=Path('/tmp/overview-v2');raw=(R/'final.z64').read_bytes()
def fixture(name,sid,room,pos,yaw=0):
 b=Builder(raw);vr=struct.unpack_from('>2I',b.code,0x11e980+sid*16);ss=next(i for i,e in enumerate(b.r.entries)if e[:2]==vr);s=bytearray(b.r.read(ss));seen=set()
 for at,op,n,ptr in headers(s,2):
  p=ptr&0xffffff
  if op==0 and p not in seen:
   seen.add(p)
   for j in range(n):struct.pack_into('>3h',s,p+j*16+2,*pos);struct.pack_into('>H',s,p+j*16+10,((round(yaw*360/65536)<<7)|127)&65535);struct.pack_into('>H',s,p+j*16+14,0xdff)
  if op==6:
   s[p]=0;s[p+1]=room
   if sid==0x49:s[p+2]=0;s[p+3]=room
 write_scene(b,sid,place(b,ss,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);d=R/name;d.mkdir(exist_ok=True);(d/'fixture.z64').write_bytes(b.r.data)
fixture('island',0x38,0,(-5790,30,950),-32768)
fixture('deep',2,0,(0,1515,0),0)
fixture('raab',1,0,(0,-200,650),-32768)
fixture('frog',0x49,5,(1080,-690,-2210),-8192)
fixture('burger',0x49,7,(-1830,-570,-1890),-32768)
fixture('bernd',0x6c,0,(1300,100,-885),-9728)
b=Builder(raw);s=b.r.read(1312);rooms=next((ptr&0xffffff,n) for _,op,n,ptr in headers(s,2)if op==4);spiders=[]
for room in range(rooms[1]):
 rv=struct.unpack_from('>2I',s,rooms[0]+room*8);rs=next((i for i,e in enumerate(b.r.entries)if e[0]<=rv[0]<rv[1]<=e[1]),None)
 if rs is None:continue
 r=b.r.read(rs)[rv[0]-b.r.entries[rs][0]:rv[1]-b.r.entries[rs][0]]
 for _,op,n,ptr in headers(r,3):
  if op!=1:continue
  for j in range(n):
   row=struct.unpack_from('>H6hH',r,(ptr&0xffffff)+j*16)
   if row[0]&0xfff==0x40:
    _,x,y,z,_,_,_,v=row;flag=v&31
    if flag in [q['flag'] for q in spiders]:continue
    # Room-specific open floor sides. No walls/props/actors are removed.
    if flag==15:pos=(x,y+1,z-180);yaw=0
    elif flag in(18,20):pos=(x-160,y+1,z);yaw=0x4000
    elif flag==17:pos=(x+160,y+1,z);yaw=-0x4000
    else:pos=(x,y+1,z+180);yaw=-32768
    spiders.append(dict(room=room,flag=flag,role=v>>5,spider=[x,y,z],start=pos,yaw=yaw));fixture(f'spider-{flag}',0x28,room,pos,yaw)
  break
(R/'spiders.json').write_text(json.dumps(spiders,indent=2));print(spiders)
