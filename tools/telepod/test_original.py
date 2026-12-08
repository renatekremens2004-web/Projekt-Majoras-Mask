"""Verify source lineage and projected silhouette, never invent a replacement."""
from pathlib import Path
import sys,json,math,hashlib
import numpy as np
from PIL import Image,ImageDraw
root=Path(sys.argv[1]);source=Path(sys.argv[2]);pod=json.loads((root/'pod.json').read_text());ref=json.loads((root/'comparison-input.json').read_text())
assert pod['provenance']['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
assert pod['provenance']['newGeometry']is False
orig=np.asarray(ref['1']['original']['vertices']);scale=80/5.9503378868
orig=orig[:,[0,2,1]]*scale*16;orig[:,2]*=-1
# Round-trip source transforms can differ by less than .001 model unit.
buckets={}
for v in orig:buckets.setdefault(tuple(np.floor(v).astype(int)),[]).append(v)
maxerr=0
for _,tri in pod['triangles']:
 for p in tri:
  v=np.asarray(p[2:5]);key=np.floor(v).astype(int);near=[]
  for dx in[-1,0,1]:
   for dy in[-1,0,1]:
    for dz in[-1,0,1]:near.extend(buckets.get(tuple(key+[dx,dy,dz]),[]))
  err=min(float(np.linalg.norm(v-n))for n in near)if near else 999
  assert err<.01,('not an original vertex',v,err)
  maxerr=max(maxerr,err)
print('PASS all exported capsule corners derive from original source vertices; maximum transform round-trip error',maxerr/16,'game units.',flush=True)
metrics=[];thumbnails=[]
for frame,views in ref.items():
 for angle,elev in[(0,15),(60,15),(120,15),(180,15),(240,15),(300,15),(0,55),(180,55)]:
  a=math.radians(angle);e=math.radians(elev);basis=np.asarray([[math.cos(a),math.sin(a),0],[-math.sin(a)*math.sin(e),math.cos(a)*math.sin(e),math.cos(e)]])
  v=np.asarray(views['original']['vertices'])@basis.T;lo=v.min(0);hi=v.max(0);span=max(hi-lo);factor=480/span
  masks=[]
  for name in['original','adapted']:
   v=(np.asarray(views[name]['vertices'])@basis.T-(lo+hi)/2)*factor+256;v[:,1]=512-v[:,1];v=np.rint(v).astype(int)
   im=Image.new('1',(512,512));draw=ImageDraw.Draw(im)
   for tri in views[name]['triangles']:draw.polygon([tuple(v[j])for j in tri],fill=1)
   masks.append(np.asarray(im,dtype=bool))
  iou=float(np.count_nonzero(masks[0]&masks[1])/np.count_nonzero(masks[0]|masks[1]));metrics.append({'frame':int(frame),'angle':angle,'elevation':elev,'silhouetteIoU':iou})
  assert iou>.98,metrics[-1]
  if angle==0 and elev==15:
   for name,m in zip(['Original','Adapted'],masks):
    im=Image.fromarray(np.uint8(m)*220).convert('RGB');thumbnails.append(im)
(root/'silhouette-check.json').write_text(json.dumps({'sourceSHA256':pod['provenance']['sha256'],'maxVertexErrorGameUnits':maxerr/16,'views':metrics},indent=2))
print('PASS silhouette overlap in 16 original/adapted closed/open views: minimum',min(m['silhouetteIoU']for m in metrics),flush=True)
canvas=Image.new('RGB',(1024,1024),(25,25,25))
for j,im in enumerate(thumbnails):canvas.paste(im,((j%2)*512,(j//2)*512))
canvas.save(root/'silhouette-comparison.png')
