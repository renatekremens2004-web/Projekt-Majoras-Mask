from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import label,distance_transform_edt
root=Path('/tmp/bond-study');out=root/'variants'
im=Image.open('/workspace/generated_images/exec-fe75ae4c-cef0-4a27-a675-bc37ac0e7474.png').convert('RGBA')
for i,name in enumerate(['Joko','Klaas']):
 c=np.array(im.crop((i*im.width//2,0,(i+1)*im.width//2,im.height)))
 lab,num=label(c[:,:,3]>128);counts=np.bincount(lab.ravel());counts[0]=0;mask=lab==counts.argmax();ys,xs=np.where(mask);c=c[ys.min():ys.max()+1,xs.min():xs.max()+1].copy()
 empty=c[:,:,3]<128;near=distance_transform_edt(empty,return_distances=False,return_indices=True);c[empty,:3]=c[near[0][empty],near[1][empty],:3];c[:,:,3]=255
 # UV-baking source is a single, padded full-head portrait.
 Image.fromarray(c).save(out/(name+'-head-source.png'))
 pixels=np.array(Image.fromarray(c[:,:,:3]).resize((64,64),Image.Resampling.LANCZOS));face=Image.fromarray(((pixels.astype(np.uint16)>>3)*255//31).astype(np.uint8));face.save(out/(name+'-face.png'))
 Image.fromarray(c[20:140,max(0,c.shape[1]//2-60):c.shape[1]//2+60,:3]).resize((32,32),Image.Resampling.LANCZOS).quantize(colors=16).convert('RGB').save(out/(name+'-hair.png'))
 skin=c[int(c.shape[0]*.85):int(c.shape[0]*.95),int(c.shape[1]*.4):int(c.shape[1]*.6),:3].reshape(-1,3).mean(axis=0).astype(np.uint8)
 Image.new('RGB',(8,8),tuple(skin)).save(out/(name+'-skin.png'))
 print(name,'portrait',c.shape,'skin',skin.tolist())
