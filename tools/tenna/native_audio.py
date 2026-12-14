"""Encode a prepared theme to portable, relocatable native N64 VADPCM channels."""
from pathlib import Path
import sys,wave,struct,json,hashlib,subprocess
import numpy as np
src,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);pcmfile=out/'Tenna-MM-Loop-32k.wav'
if src.resolve()!=pcmfile.resolve():subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-ar','32000','-ac','2','-c:a','pcm_s16le',str(pcmfile)],check=True)
with wave.open(str(pcmfile),'rb')as f:pcm=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2)
pcm=pcm[:len(pcm)//16*16];payload=bytearray();channels=[];audits=[];convert='/tmp/brundle-mm-ref/tools/audio/sampleconv/sampleconv'
for j in range(2):
 p=out/f'channel-{j}.wav';a=p.with_suffix('.aifc');decoded=out/f'channel-{j}-decoded.wav'
 with wave.open(str(p),'wb')as f:f.setparams((1,2,32000,len(pcm),'NONE',''));f.writeframes(pcm[:,j].astype('<i2').tobytes())
 subprocess.run([convert,'vadpcm',str(p),str(a)],check=True,stdout=subprocess.DEVNULL);subprocess.run([convert,'pcm16',str(a),str(decoded)],check=True,stdout=subprocess.DEVNULL)
 raw=a.read_bytes();chunks={};at=12
 while at<len(raw):tag,n=struct.unpack_from('>4sI',raw,at);chunks[tag]=raw[at+8:at+8+n];at+=8+n+n%2
 app=chunks[b'APPL'];order,pred=struct.unpack_from('>2H',app,18);book=struct.pack('>2I',order,pred)+app[22:];data=chunks[b'SSND'][8:]
 with wave.open(str(decoded),'rb')as f:x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
 correlation=float(np.corrcoef(pcm[:,j],x[:len(pcm)])[0,1]);assert correlation>.98
 while len(payload)%16:payload.append(0)
 sampleoff=len(payload);payload.extend(data)
 while len(payload)%16:payload.append(0)
 bookoff=len(payload);payload.extend(book)
 channels.append({'sampleOffset':sampleoff,'sampleBytes':len(data),'bookOffset':bookoff,'bookBytes':len(book),'loopStart':0,'loopEnd':len(pcm),'loopCount':4294967295,'loopState':list(map(int,x[:16])),'tuning':1.0});audits.append({'channel':j,'correlation':correlation,'decodedPeak':float(abs(x.astype(float)).max()/32768)});p.unlink();decoded.unlink()
(out/'Tenna-Audio.bin').write_bytes(payload)
r={'name':'Tenna theme','title':'MIKE, the BOARD, please!','sampleRate':32000,'sampleFrames':len(pcm),'loopSeconds':len(pcm)/32000,'codec':'native Nintendo 64 VADPCM','channels':channels,'payloadBytes':len(payload),'payloadSHA256':hashlib.sha256(payload).hexdigest(),'expectedSequenceVoices':2,'suggestedGameChannelVolume':108,'gameplayMusicActivated':False,'placement':None,'codecReadback':audits}
(out/'Tenna-Audio.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
