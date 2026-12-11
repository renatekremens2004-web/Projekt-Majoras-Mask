"""Replace the existing Jabu program-17 stream, preserving laboratory program 16."""
from pathlib import Path
import sys,struct,subprocess,wave,json
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from reader import *
from build_native import Builder,append
b=Builder(Path(sys.argv[1]).read_bytes());p=Path(sys.argv[3]);p.mkdir(parents=True,exist_ok=True);rate=32000;length=round((80*60/90)*rate)//16*16
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[2],'-ar',str(rate),'-ac','1','-c:a','pcm_s16le',str(p/'loop.wav')],check=True)
with wave.open(str(p/'loop.wav'),'rb')as w:pcm=w.readframes(length)
with wave.open(str(p/'loop.wav'),'wb')as w:w.setparams((1,2,rate,length,'NONE',''));w.writeframes(pcm)
conv=sys.argv[5]if len(sys.argv)>5 else '/tmp/brundle-mm-ref/tools/audio/sampleconv/sampleconv';subprocess.run([conv,'vadpcm',str(p/'loop.wav'),str(p/'loop.aifc')],check=True,stdout=subprocess.DEVNULL);subprocess.run([conv,'pcm16',str(p/'loop.aifc'),str(p/'decoded.wav')],check=True,stdout=subprocess.DEVNULL)
a=(p/'loop.aifc').read_bytes();off=12;chunks={}
while off<len(a):
 k,n=struct.unpack_from('>4sI',a,off);chunks[k]=a[off+8:off+8+n];off+=8+n+n%2
app=chunks[b'APPL'];order,pred=struct.unpack_from('>2H',app,18);book=struct.pack('>2I',order,pred)+app[22:];sample=chunks[b'SSND'][8:]
with wave.open(str(p/'decoded.wav'),'rb')as w:state=struct.pack('>16h',*struct.unpack('<16h',w.readframes(16)))
e=0x132a70;fontoff,fontsize=struct.unpack_from('>2I',b.code,e);ab=b.r.entries[3][2];font=bytearray(b.r.data[ab+fontoff:ab+fontoff+fontsize]);assert b.code[e+12]==18 and font[0x4c:0x50]!=bytes(4)
# Place raw cartridge sample and expanded font together in the existing dedicated Jabu audio slot.
payload=bytearray(sample);payload.extend(bytes(-len(payload)%16));fontStart=len(payload);bo=append(font,book,16);lo=append(font,struct.pack('>4I',0,length,0xffffffff,length)+state,16);so=append(font,bytes(16),16);ins=append(font,bytes(32),16);env=append(font,struct.pack('>6h',1,32700,1000,32700,-1,0),4)
struct.pack_into('>4BIIfIfIf',font,ins,0,0,127,0xf5,env,0,0,so,rate/32000,0,0);struct.pack_into('>I',font,0x4c,ins);font.extend(bytes(-len(font)%16));payload.extend(font)
seq=bytearray.fromhex('dd3c db7f d70001 900010 fdffff fb000a 00 c111 c4 df7f dd40 d400 88001d ea 67ffff7f fb001d');seq.extend(bytes(-len(seq)%16));seqStart=len(payload);payload.extend(seq)
place(b,1587,payload,compress=False);physical=b.r.entries[1587][2];struct.pack_into('>4I',font,so,0x08000000|len(sample),physical,lo,bo);payload[fontStart:fontStart+len(font)]=font;place(b,1587,payload,grow=False,compress=False)
struct.pack_into('>2I',b.code,e,physical+fontStart-ab,len(font));b.code[e+12]=18
# Keep the stable music fields at +232; later renderer fields follow the hint IDs.
ov=bytearray(b.r.read(1583));info=16+struct.unpack_from('>h',ov,18)[0];struct.pack_into('>2I',ov,info+232,physical+seqStart,len(seq));place(b,1583,ov,grow=False)
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data);target=Path(sys.argv[4])
with target.open('wb')as f:
 for off in range(0,len(b.r.data),65536):
  chunk=b.r.data[off:off+65536]
  if any(chunk):f.write(chunk)
  else:f.seek(len(chunk),1)
 f.truncate(len(b.r.data))
report={'loopSamples':length,'sampleRate':rate,'seconds':length/rate,'ADPCMBytes':len(sample),'fontBytes':len(font),'JabuProgram':17,'labProgram16Preserved':True,'existingJabuStreamReplaced':True,'musicRom':physical+seqStart,'sequenceBytes':len(seq),'streamingVoices':1,'nativeMasterVolume':127};(p/'install.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
