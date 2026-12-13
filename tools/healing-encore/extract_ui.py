"""Extract byte-original PAL ocarina UI, adding a Noto Music bass-clef glyph."""
from pathlib import Path
from struct import pack
import sys,re,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'brundle-labor'),str(T/'layton')]
from build_native import Builder
rom,o=map(Path,sys.argv[1:]);o.mkdir(parents=True,exist_ok=True);b=Builder(rom.read_bytes());parameter=b.r.read(1143);message=b.r.read(37);font=b.r.read(39)
assert len(font)==0x4e00
text=(T/'joko-klaas/font_widths.h').read_text().split('sNESFontWidths[160] = {')[1].split('}')[0];widths=[float(n)for n in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',text,flags=re.S))];assert len(widths)==160
blob=bytearray(parameter[0x24a0:0x29a0]);assert len(blob)==0x500
blob+=parameter[0x29a0:0x2aa0];assert len(blob)==0x600
blob+=message[0x2000:0x3000];assert len(blob)==0x1600
blob+=message[0:0x1000];assert len(blob)==0x2600
blob+=font;assert len(blob)==0x7400
blob+=bytes(round(w*3)for w in widths);assert len(blob)==0x74a0
from PIL import Image,ImageFont,ImageDraw
musicfont=Path('/usr/share/fonts/truetype/noto/NotoMusic-Regular.ttf');f=ImageFont.truetype(str(musicfont),256)
mask=Image.new('L',(512,512));draw=ImageDraw.Draw(mask);draw.text((16,16),'\U0001d122',font=f,fill=255);mask=mask.crop(mask.getbbox());mask.thumbnail((112,112),Image.Resampling.LANCZOS)
canvas=Image.new('L',(128,256));canvas.paste(mask,((128-mask.width)//2,(256-mask.height)//2));canvas=canvas.resize((16,32),Image.Resampling.LANCZOS);canvas.save(o/'Bass-Clef-NotoMusic.png');a=list(canvas.getdata());bass=bytes((a[j]>>4)<<4|(a[j+1]>>4)for j in range(0,len(a),2));assert len(bass)==256;blob+=bass;assert len(blob)==0x75a0
(o/'icons.bin').write_bytes(blob)
metadata={'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),'icons':{'offset':0,'format':'IA8','width':16,'height':16,'count':5,'order':['A','C-down','C-right','C-left','C-up'],'dma':1143,'sourceOffsets':[0x24a0+j*256 for j in range(5)]},'clef':{'offset':0x500,'format':'I4','width':16,'height':32,'dma':1143,'sourceOffset':0x29a0},'staff':{'offset':0x600,'format':'IA4','width':128,'height':64,'dma':37,'sourceOffset':0x2000},'textbox':{'offset':0x1600,'format':'IA4','width':128,'height':64,'dma':37,'sourceOffset':0},'font':{'offset':0x2600,'format':'I4','width':16,'height':16,'glyphs':156,'firstCode':32,'stride':128,'dma':39},'fontWidths':{'offset':0x7400,'count':160,'units':'quarter pixels at native text scale0.75'},'bassClef':{'offset':0x74a0,'format':'I4','width':16,'height':32,'font':'Noto Music Regular','unicode':'U+1D122','source':str(musicfont),'antialiasing':'8x supersampled font glyph','originalMM':False},'originalMMBytes':0x7400,'allOtherImageBytesCopiedVerbatimFromOriginalMM':True}
(o/'icons.json').write_text(json.dumps(metadata,indent=2));print(metadata)
