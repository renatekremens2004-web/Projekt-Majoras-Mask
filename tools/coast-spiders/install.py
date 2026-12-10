"""Eight original Oceanside token flags transferred to native animated ambush spiders."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import sys,json
T=Path(__file__).resolve().parents[1];sys.path.insert(0,str(T/'layton'));from reader import place
from build_native import Builder,append,add_dma,headers,segment_ptr,write_scene,romio
from build import object_text
ACTOR=0x40
# room, original flag, model, floor position. Shared model data, private original token flags.
SPIDERS=[(3,15,0,(280,-120,-1130)),(3,16,1,(280,-120,-1390)),(1,11,0,(-30,-120,-1590)),(1,17,1,(-60,180,-1140)),(2,20,0,(-890,180,-1030)),(2,18,2,(-470,180,-1190)),(3,19,0,(580,-120,-1150)),(5,26,1,(-650,-120,-1610))]
FLAGS={r[1]for r in SPIDERS}
def install(b,root):
 code,sym=object_text(root/'actor.o');ts=(160+len(code)+15)&~15;data=bytearray(ts);data[160:160+len(code)]=code;profile=append(data,bytes(32),16);info=append(data,bytes(3*68),16)
 for role,name in enumerate(('granny','anaconda','spider')):
  m=json.loads((root/name/'baked/mesh.json').read_text());at=info+role*68;anchor=append(data,(root/name/'baked/mesh.bin').read_bytes(),16);pack_into('>6I',data,at,anchor-at,m['display'],m['rig'],m['frames'],m['bones'],m['pool']);collider=bytearray(44);collider[:6]=bytes([0,0,9,0,0,1]);pack_into('>I',collider,0x14,0x3820);collider[0x1d]=1;pack_into('>3h',collider,32,36,80 if role==0 else 48,0);data[at+24:at+68]=collider
 for j,name in enumerate(('init','destroy','update','draw')):
  origin=j*40;delta=(160+sym[name]-origin-24)//4;pack_into('>10I',data,origin,0x27bdffe0,0xafbf001c,0x04110001,0,0x27e60000|((info-origin-16)&65535),0x04110000|(delta&65535),0,0x8fbf001c,0x03e00008,0x27bd0020)
 base=0x80c80000;pack_into('>HBBIHHI4I',data,profile,ACTOR,5,0,0x30,1,0,0x1e0+47*128+256,*(base+j*40 for j in range(4)));data.extend(bytes(-len(data)%16));ft=pack('>9I',ts,len(data)-ts,0,0,4,*[0x82000000|(profile-ts+j)for j in(16,20,24,28)]);ft+=bytes(-(len(ft)+4)%16);data.extend(ft+pack('>I',len(ft)+4));overlay_slot,vr=add_dma(b,data);entry=0x109b20+ACTOR*32;assert b.code[entry:entry+32]==bytes(32);pack_into('>8I',b.code,entry,*vr,base,base+len(data),0,base+profile,0,0)
 scene=bytearray(b.r.read(1312));removed=[];changed=[];ordinary=set();unique_lists=0
 for roomno in(0,1,2,3,5):
  slot=1313+roomno;room=bytearray(b.r.read(slot));old=b.r.entries[slot][:2];lists={}
  for at,op,n,ptr in list(headers(room)):
   if op!=1:continue
   p=ptr&0xffffff
   if p not in lists:
    actors=[]
    for k in range(n):
     raw=bytearray(room[p+k*16:p+(k+1)*16]);aid=u('>H',raw)[0]&0xfff;params=u('>H',raw,14)[0];f=(params&0xfc)>>2
     if aid==0x50 and f in FLAGS:removed.append([roomno,f]);continue
     if aid==0x1e7 and ((params>>2)&31)in(16,17,18):changed.append([roomno,'trigger',f]);continue
     if aid==0x82 and u('>H',raw,12)[0]==383 and (params&31)in FLAGS:pack_into('>H',raw,12,127);changed.append([roomno,'pot',params&31])
     if aid==0x210 and (params&31)in FLAGS and not(params&32):pack_into('>H',raw,14,params|32);changed.append([roomno,'picture',params&31])
     if aid==0x50:ordinary.add(f)
     actors.append(raw)
    for r,f,role,pos in SPIDERS:
     if r==roomno:actors.append(pack('>H6hH',ACTOR,*pos,7,0,127,(role<<5)|f))
    lists[p]=(append(room,b''.join(actors)),len(actors));unique_lists+=1
   newat,nn=lists[p];room[at+1]=nn;pack_into('>I',room,at+4,segment_ptr(3,newat))
  new=place(b,slot,room)
  for at,op,n,ptr in headers(scene,2):
   if op==4:
    for k in range(n):
     pos=(ptr&0xffffff)+k*8
     if u('>2I',scene,pos)==old:pack_into('>2I',scene,pos,*new)
 assert sorted(set(f for r,f in removed))==[15,16,17,18],removed
 assert sorted(set((r,t,f)for r,t,f in changed))==[(1,'pot',11),(2,'picture',20),(3,'picture',19),(3,'trigger',16),(3,'trigger',17),(3,'trigger',18),(5,'pot',26)],changed
 assert not ordinary&FLAGS
 write_scene(b,0x28,place(b,1312,scene));return dict(spiders=SPIDERS,removed=removed,changed=changed,originalTokenFlags=sorted(FLAGS),eachGiantTokens=1,totalTokens=30,nativeActorBytes=len(data),perInstanceBytes=0x1e0+47*128+256,sharedModels=3,instanceCount=8,modelTriangles=[310,850,364],scene=0x28,actor=ACTOR,overlaySlot=overlay_slot)
if __name__=='__main__':
 source,root,out=map(Path,sys.argv[1:]);b=Builder(source.read_bytes());result=install(b,root);place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);out.write_bytes(b.r.data);(root/'build.json').write_text(json.dumps(result,indent=2));print(result)
