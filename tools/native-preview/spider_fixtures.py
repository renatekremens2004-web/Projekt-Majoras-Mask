from pathlib import Path
import sys,struct,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'layton'));from reader import *
from build_native import Builder,headers,write_scene
import argparse
ap=argparse.ArgumentParser();ap.add_argument('production',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();root=args.output;root.mkdir(parents=True,exist_ok=True);rom=args.production.read_bytes()
settings=[('Kueste-Granny',0x28,1312,3,15,(280,-119,-1260),0),('Kueste-Anaconda',0x28,1312,3,16,(280,-119,-1260),23040),('Kueste-Schwarze-Spinne',0x28,1312,2,18,(-600,181,-1190),11520),('Sumpf-Riesenspinne',0x27,1305,5,1,(-190,121,-2470),23040)]
for name,scene,slot,room,flag,pos,yaw in settings:
 b=Builder(rom);s=bytearray(b.r.read(slot))
 for at,op,n,ptr in headers(s,2):
  p=ptr&0xffffff
  if op==0:struct.pack_into('>3h',s,p+2,*pos);struct.pack_into('>h',s,p+10,yaw);struct.pack_into('>H',s,p+14,0xdff)
  if op==6:s[p]=0;s[p+1]=room
 write_scene(b,scene,place(b,slot,s));place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);(root/(name+'.z64')).write_bytes(b.r.data);(root/'videos'/name).mkdir(parents=True,exist_ok=True)
