"""Native top-hat object, item-get mesh and inventory assets from supplied model."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
from PIL import Image,ImageDraw,ImageFont
from hat import geometry
from reader import place,yaz,romio
import mesh

def replace_yar(data,which,replacement):
 head=u('>I',data)[0];n=head//4-1;assert 0<=which<n
 offsets=[0]+list(u('>'+str(n)+'I',data,4));payload=bytearray();ends=[]
 for j in range(n):
  blob=yaz(replacement)if j==which else data[head+offsets[j]:head+offsets[j+1]]
  payload.extend(blob);payload.extend(bytes(-len(payload)%16));ends.append(len(payload))
 return pack('>'+str(n+1)+'I',head,*ends)+payload

def gi_model(root):
 faces=[]
 for f in geometry(root/'model/model.dae'):
  faces.append([(uv[0],1-uv[1],p[0]*22,p[1]*26,p[2]*22,*n)for p,n,uv in f])
 data,dl,report=mesh.convert({('Eye',str(root/'model/textures/lambert1_albedo.jpg')):faces},False)
 base=0;done=set()
 def fix(at):
  while at not in done:
   done.add(at);a,b=u('>2I',data,at)
   if a>>24==0xde:fix(b&0xffffff)
   if a>>24 in(1,0xfd,0xde)and b>>24==0xb:pack_into('>I',data,at+4,0x06000000|base+(b&0xffffff))
   if a>>24==0xdf:return
   at+=8
 fix(dl);empty=len(data);data.extend(pack('>2I',0xdf000000,0));assert len(data)<=0x2000
 return data,dl,empty

def name_texture(text):
 im=Image.new('L',(512,64));d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',42);box=d.textbbox((0,0),text,font=font);d.text(((512-(box[2]-box[0]))//2,2-box[1]),text,font=font,fill=255)
 im=im.resize((128,16),Image.Resampling.LANCZOS);values=[]
 for p in im.getdata():values.append(((round(p/255*7)<<1)|1)if p>16 else 0)
 return bytes((a<<4)|b for a,b in zip(values[::2],values[1::2]))

def install(b,root,worn,icon):
 gi,display,empty=gi_model(root);assert len(worn)<=0x3800
 pattern=pack('>2I',0x060013d0,0x060016b0);at=b.code.find(pattern);assert at>=0 and b.code.find(pattern,at+1)<0
 pack_into('>2I',b.code,at,0x06000000|display,0x06000000|empty)
 for objectid,slot,data in((0x1de,678,worn),(0x104,811,gi)):
  vr=place(b,slot,data);pack_into('>2I',b.code,0x11d420+objectid*8,*vr)
 im=Image.open(icon).convert('RGBA').resize((32,32),Image.Resampling.LANCZOS)
 icons=replace_yar(bytes(b.r.read(27)),0x36,im.tobytes());place(b,27,icons,grow=False,compress=False)
 for slot,text in enumerate(("Layton's Top Hat",'Layton-Zylinder','Chapeau de Layton','Sombrero de Layton'),19):
  place(b,slot,replace_yar(bytes(b.r.read(slot)),0x36,name_texture(text)),grow=False,compress=False)
 return {'wornBytes':len(worn),'itemGetBytes':len(gi),'truthSlotRetained':True,'inventoryIconFromSuppliedHat':True}
