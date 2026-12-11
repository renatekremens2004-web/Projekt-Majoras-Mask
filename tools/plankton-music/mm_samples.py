"""Extract native MM PAL Rev 1 music fonts and decode its VADPCM samples.
Format/decoder reference: ZeldaRET MM tools/audio/sampleconv, CC0-1.0.
Only the existing source ROM's sample data and predictor books are used.
"""
import struct,json,math,sys,argparse,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/joko-klaas'));import romio
ap=argparse.ArgumentParser();ap.add_argument('rom',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--fonts',default='3');ap.add_argument('--drums',default='',help='Native drum indices, comma separated');ap.add_argument('--drum-font',type=int,default=3);args=ap.parse_args();source=args.rom.read_bytes();assert hashlib.sha256(source).hexdigest()=='f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297'
romio.DMA_OFFSET=0x1a8d0;r=romio.Rom(source);code=bytes(r.read(49));ab=bytes(r.read(3));at=bytes(r.read(5));samples={};instruments=[]
def decode(blob,sp,sbank):
 bits,addr,lp,bp=struct.unpack_from('>4I',blob,sp);codec=bits>>28;size=bits&0xffffff;assert codec in [0,3];key=(sbank,addr,size)
 if key in samples:return key
 lstart,lend,lcount,ltotal=struct.unpack_from('>4I',blob,lp);order,predictors=struct.unpack_from('>II',blob,bp);assert order in [1,2]
 book=np.array(struct.unpack_from('>'+str(order*predictors*8)+'h',blob,bp+8)).reshape(predictors,order,8).tolist();saddr,ssize=struct.unpack_from('>II',code,0x133700+sbank*16)
 if not ssize:saddr,ssize=struct.unpack_from('>II',code,0x133700+saddr*16)
 raw=at[saddr+addr:saddr+addr+size];fs=9 if codec==0 else 5;state=[0]*16;out=[]
 for off in range(0,len(raw),fs):
  frame=raw[off:off+fs].ljust(fs,b'\0');scale=1<<(frame[0]>>4);pred=frame[0]&15;assert pred<predictors,(font,program,key,codec,off,frame.hex(),predictors,saddr)
  nib=[]
  for v in frame[1:]:
   vs=[v>>4,v&15]if codec==0 else[(v>>s)&3 for s in [6,4,2,0]];nib.extend((x-(16 if codec==0 else 4)if x>=(8 if codec==0 else 2)else x)*scale for x in vs)
  for half in [0,1]:
   history=state[16-order:]if half==0 else state[8-order:8]
   vals=nib[half*8:half*8+8]
   for i in range(8):
    value=(vals[i]<<11)+sum(book[pred][j][i]*history[j]for j in range(order))+sum(book[pred][order-1][i-j-1]*vals[j]for j in range(i))
    state[half*8+i]=value>>11
  out.extend(max(-32768,min(32767,v))for v in state)
 assert len(out)>=lend,(key,len(out),lend)
 samples[key]={'pcm':np.array(out,dtype=np.int16),'loop_start':lstart,'loop_end':lend,'looped':bool(lcount),'codec':codec,'sample_addr':addr,'size':size,'sample_bank':sbank}
 return key
assert code[0x132a30:0x132a40]==struct.pack('>HHIII',41,0,0,0,0)
assert code[0x1336f0:0x133700]==struct.pack('>HHIII',3,0,0,0,0)
for font in map(int,args.fonts.split(',')):
 off,size,medium,cache,bankword,counts,sfx=struct.unpack_from('>IIbbHHH',code,0x132a40+font*16);blob=ab[off:off+size];ni=counts>>8;bank=bankword>>8
 for program in range(ni):
  ptr=struct.unpack_from('>I',blob,8+program*4)[0]
  if not ptr:continue
  relocated,lo,hi,decay=struct.unpack_from('>4B',blob,ptr);env=struct.unpack_from('>I',blob,ptr+4)[0];regions=[]
  for a,z,pos in [(0,lo+20,ptr+8),(lo+21,hi+21,ptr+16),(hi+22,127,ptr+24)]:
   sp,tuning=struct.unpack_from('>If',blob,pos)
   if sp and a<=z:regions.append({'range':[max(0,a),min(127,z)],'sample':decode(blob,sp,bank),'tuning':tuning})
  instruments.append({'font':font,'program':program,'regions':regions,'envelope':env,'decay_index':decay})
if args.drums:
 font=args.drum_font;off,size,medium,cache,bankword,counts,sfx=struct.unpack_from('>IIbbHHH',code,0x132a40+font*16);blob=ab[off:off+size];bank=bankword>>8;table=struct.unpack_from('>I',blob,0)[0]
 for program in map(int,args.drums.split(',')):
  assert 0<=program<(counts&255);ptr=struct.unpack_from('>I',blob,table+program*4)[0];assert ptr
  decay,pan,loaded,pad=struct.unpack_from('>4B',blob,ptr);sp,tuning,env=struct.unpack_from('>IfI',blob,ptr+4)
  instruments.append({'font':font,'program':128+program,'nativeDrum':program,'regions':[{'range':[0,127],'sample':decode(blob,sp,bank),'tuning':tuning}],'envelope':env,'decay_index':decay,'pan':pan})
print('samples',len(samples),'instruments',len(instruments))
OUT=args.output;OUT.mkdir(parents=True,exist_ok=True)
for i,(key,s)in enumerate(samples.items()):s['id']=i;np.save(OUT/(str(i)+'.npy'),s['pcm'])
for inst in instruments:
 for region in inst['regions']:region['sample']=samples[tuple(region['sample'])]['id']
(OUT/'instruments.json').write_text(json.dumps(instruments,indent=2));(OUT/'samples.json').write_text(json.dumps([{k:v for k,v in s.items()if k!='pcm'}for s in samples.values()],indent=2))
(OUT/'source.json').write_text(json.dumps({'rom_sha256':hashlib.sha256(source).hexdigest(),'audiobank_dma':3,'audiotable_dma':5,'code_dma':49,'native_soundfont_ids':list(map(int,args.fonts.split(','))),'original_audiobank_sha256':hashlib.sha256(ab).hexdigest(),'original_audiotable_sha256':hashlib.sha256(at).hexdigest()},indent=2)+'\n')
