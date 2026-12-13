"""Append a two-voice MM-only stream, retaining the existing font-11 programs."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import subprocess,wave,sys
import numpy as np
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'brundle-labor')]
from build_native import append

def prepare(b,source,out,voice):
 out.mkdir(exist_ok=True,parents=True)
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-ar','32000','-ac','2','-c:a','pcm_s16le',str(out/'stereo.wav')],check=True)
 with wave.open(str(out/'stereo.wav'),'rb')as w:pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)
 length=len(pcm)//16*16;pcm=pcm[:length];enc=[]
 for ch,name in enumerate(('left','right','cry')):
  path=out/(name+'.wav')
  if ch<2:
   with wave.open(str(path),'wb')as w:w.setparams((1,2,32000,length,'NONE',''));w.writeframes(pcm[:,ch].astype('<i2').tobytes())
  else:
   import shutil
   shutil.copyfile(voice,path)
   with wave.open(str(path),'rb')as w:cryLength=w.getnframes();cryRate=w.getframerate()
   assert cryRate==16000
  af=path.with_suffix('.aifc');dec=out/(name+'-decoded.wav');conv='/tmp/brundle-mm-ref/tools/audio/sampleconv/sampleconv'
  subprocess.run([conv,'vadpcm',str(path),str(af)],check=True,stdout=subprocess.DEVNULL);subprocess.run([conv,'pcm16',str(af),str(dec)],check=True,stdout=subprocess.DEVNULL)
  raw=af.read_bytes();chunks={};at=12
  while at<len(raw):
   tag,n=u('>4sI',raw,at);chunks[tag]=raw[at+8:at+8+n];at+=8+n+n%2
  app=chunks[b'APPL'];order,pred=u('>2H',app,18)
  with wave.open(str(dec),'rb')as w:state=pack('>16h',*u('<16h',w.readframes(16)))
  enc.append((chunks[b'SSND'][8:],pack('>2I',order,pred)+app[22:],state))
 template=Path(__file__).with_name('stream.mus').read_text().replace('instr 16','instr 5').replace('instr 17','instr 6');(out/'stream.mus').write_text(template)
 subprocess.run(['/tmp/layton/seq64/seq64_console','--in='+str(out/'stream.mus'),'--out='+str(out/'stream.aseq'),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=subprocess.DEVNULL)
 e=0x132a40+11*16;off,n=u('>2I',b.code,e);ab=b.r.entries[3][2];font=bytearray(b.r.data[ab+off:ab+off+n]);original=bytes(font);assert b.code[e+12]==10 and font[28:40]==bytes(12)
 payload=bytearray();positions=[append(payload,sample,16)for sample,book,state in enc];fs=append(payload,b'',16);heads=[]
 for ch,(sample,book,state)in enumerate(enc):
  bo=append(font,book,16);lo=append(font,pack('>4I',0,length if ch<2 else cryLength,0xffffffff if ch<2 else 0,length if ch<2 else 0)+(state if ch<2 else b''),16);so=append(font,bytes(16),16);ins=append(font,bytes(32),16);env=append(font,pack('>6h',1,32700,1000,32700,-1,0),4)
  pack_into('>4BIIfIfIf',font,ins,0,0,127,0xf5,env,0,0,so,1. if ch<2 else .5,0,0);pack_into('>I',font,28+ch*4,ins);heads.append((so,lo,bo))
 font.extend(bytes(-len(font)%16));payload.extend(font);sq=append(payload,(out/'stream.aseq').read_bytes(),16);ticks=round(cryLength/cryRate*96)+2
 cryText=f'''_start:
    mutebhv 32
    mutescale 50
    initchan 0x0001
    startchan 0, _channel
    svol 115
    tempo 120
    delay {ticks}
    end
_channel:
    shortoff
    startlayer 0, _voice
    cvol 127
    cpan 64
    reverb 0
    instr 7
    delay {ticks}
    end
_voice:
    ltp 0
    notedv 39, {ticks}, 120
    end
'''
 (out/'cry.mus').write_text(cryText)
 subprocess.run(['/tmp/layton/seq64/seq64_console','--in='+str(out/'cry.mus'),'--out='+str(out/'cry.aseq'),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=subprocess.DEVNULL)
 cry=append(payload,(out/'cry.aseq').read_bytes(),16);payload.extend(bytes(-len(payload)%16))
 assert font[:28]==original[:28]and font[40:len(original)]==original[40:]
 def relocate(physical):
  for pos,(sample,book,state),(so,lo,bo)in zip(positions,enc,heads):pack_into('>4I',payload,fs+so,0x08000000|len(sample),physical+pos,lo,bo)
  pack_into('>2I',b.code,e,physical+fs-ab,len(font))
  return {'sequenceOffset':physical+sq,'sequenceBytes':len((out/'stream.aseq').read_bytes()),'privateFontList':0x208,'seconds':length/32000,'programs':[5,6,7],'voices':2,'crySequenceOffset':physical+cry,'crySequenceBytes':len((out/'cry.aseq').read_bytes()),'crySeconds':cryLength/cryRate,'cryIsOneShot':True}
 return payload,relocate
