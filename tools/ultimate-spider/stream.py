"""Append two private MM-rendered stream instruments, retaining every original font-11 sound."""
from pathlib import Path
from struct import pack,pack_into,unpack_from as u
import subprocess,wave
from build_native import append

def encode_channels(wav,out):
 out.mkdir(parents=True,exist_ok=True);subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-ac','2','-ar','32000','-c:a','pcm_s16le',str(out/'stereo.wav')],check=True)
 import numpy as np
 with wave.open(str(out/'stereo.wav'),'rb')as w:pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)
 length=len(pcm)//16*16;pcm=pcm[:length];enc=[]
 for ch in range(2):
  p=out/f'{ch}.wav'
  with wave.open(str(p),'wb')as w:w.setparams((1,2,32000,length,'NONE',''));w.writeframes(pcm[:,ch].astype('<i2').tobytes())
  conv='/tmp/brundle-mm-ref/tools/audio/sampleconv/sampleconv';af=p.with_suffix('.aifc');dec=out/f'{ch}-decoded.wav';subprocess.run([conv,'vadpcm',str(p),str(af)],check=True,stdout=subprocess.DEVNULL);subprocess.run([conv,'pcm16',str(af),str(dec)],check=True,stdout=subprocess.DEVNULL)
  raw=af.read_bytes();chunks={};at=12
  while at<len(raw):tag,n=u('>4sI',raw,at);chunks[tag]=raw[at+8:at+8+n];at+=8+n+n%2
  app=chunks[b'APPL'];order,pred=u('>2H',app,18)
  with wave.open(str(dec),'rb')as w:state=pack('>16h',*u('<16h',w.readframes(16)))
  enc.append((chunks[b'SSND'][8:],pack('>2I',order,pred)+app[22:],state))
 return length,enc

def prepare(b,wav,out):
 length,enc=encode_channels(wav,out)
 e=0x132a40+11*16;off,n=u('>2I',b.code,e);ab=b.r.entries[3][2];old=bytes(b.r.data[ab+off:ab+off+n]);assert b.code[e+12]==10
 font=bytearray(old[:48]+bytes(16)+old[48:]);seen=set()
 def pos(p):return p+16 if p>=48 else p
 def ptr(at):
  value=u('>I',old,at)[0]
  if value:pack_into('>I',font,pos(at),pos(value))
  return value
 def sample(p):
  if not p or ('s',p)in seen:return
  seen.add(('s',p));ptr(p+8);ptr(p+12)
 def instrument(p):
  if not p:return
  ptr(p+4)
  for at in (p+8,p+16,p+24):sample(ptr(at))
 drum=ptr(0);sfx=ptr(4)
 for j in range(10):instrument(ptr(8+j*4))
 if drum:
  for j in range(b.code[e+13]):
   p=ptr(drum+j*4)
   if p:sample(ptr(p+4));ptr(p+12)
 if sfx:
  for j in range(u('>H',b.code,e+14)[0]):sample(ptr(sfx+j*8))
 payload=bytearray();positions=[append(payload,sampledata,16)for sampledata,book,state in enc];fs=append(payload,b'',16);heads=[]
 for j,(sampledata,book,state)in enumerate(enc):
  bo=append(font,book,16);lo=append(font,pack('>4I',0,length,0xffffffff,length)+state,16);so=append(font,bytes(16),16);ins=append(font,bytes(32),16);env=append(font,pack('>6h',1,32700,1000,32700,-1,0),4)
  pack_into('>4BIIfIfIf',font,ins,0,0,127,0xf5,env,0,0,so,1.,0,0);pack_into('>I',font,48+j*4,ins);heads.append((so,lo,bo))
 font.extend(bytes(-len(font)%16));payload.extend(font)
 template=(Path(__file__).resolve().parents[1]/'patrick/stream.mus').read_text().replace('instr 16','instr 10').replace('instr 17','instr 11').replace('cvol 127','cvol 108');(out/'stream.mus').write_text(template)
 subprocess.run(['/tmp/layton/seq64/seq64_console','--in='+str(out/'stream.mus'),'--out='+str(out/'stream.aseq'),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=subprocess.DEVNULL);seq=(out/'stream.aseq').read_bytes();sq=append(payload,seq,16);payload.extend(bytes(-len(payload)%16))
 # Verify rebasing leaves all original sample headers, tuning and PCM references intact.
 for kind,p in seen:
  assert old[p:p+8]==font[pos(p):pos(p)+8]
  for at in(p+8,p+12):assert pos(u('>I',old,at)[0])==u('>I',font,pos(at))[0]or u('>I',old,at)[0]==0
 def relocate(physical):
  for off,(sampledata,book,state),(so,lo,bo)in zip(positions,enc,heads):pack_into('>4I',payload,fs+so,0x08000000|len(sampledata),physical+off,lo,bo)
  pack_into('>2I',b.code,e,physical+fs-ab,len(font));b.code[e+12]=12
  return {'sequencePhysical':physical+sq,'sequenceBytes':len(seq),'fontList':0x208,'seconds':length/32000,'programs':[10,11],'originalFont11SamplesPreserved':len(seen),'fontBytes':len(font),'voices':2,'gameChannelVolume':108}
 return payload,relocate
