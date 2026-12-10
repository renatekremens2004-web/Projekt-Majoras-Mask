"""Rasterize the supplied guide as tiled native N64 I4 pages."""
from pathlib import Path
import sys,json
import fitz
from PIL import Image,ImageDraw,ImageFont
pdf,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
doc=fitz.open(pdf);manifest=[]
for i,page in enumerate(doc):
 pix=page.get_pixmap(matrix=fitz.Matrix(480/page.rect.width,618/page.rect.height),colorspace=fitz.csGRAY,alpha=False)
 im=Image.frombytes('L',(pix.width,pix.height),pix.samples).resize((480,618),Image.Resampling.LANCZOS)
 canvas=Image.new('L',(512,640),255);canvas.paste(im,(16,11));data=bytearray()
 for ty in range(0,640,64):
  for tx in range(0,512,64):
   for y in range(64):
    for x in range(0,64,2):
     a=canvas.getpixel((tx+x,ty+y))>>4;b=canvas.getpixel((tx+x+1,ty+y))>>4;data.append(a<<4|b)
 (out/f'page-{i:02}.i4').write_bytes(data);im.save(out/f'page-{i:02}.png');manifest.append({'page':i+1,'bytes':len(data)})
(out/'pages.json').write_text(json.dumps(manifest,indent=2));print('guide pages',len(doc))
