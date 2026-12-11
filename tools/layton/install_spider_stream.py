"""Install the MM-only Spider Dance mix as two cartridge-streamed stereo notes.
BASE.z64 MIX.wav STREAM.aseq OUTPUT_DIR FINAL.z64 [GAIN]
Preserves all original font-32 instruments/drums and the complete font-3 data
(including the accepted laboratory and Bull Worm programs 16/17).
"""
from pathlib import Path
from struct import unpack_from,pack_into,pack
import hashlib,json,subprocess,sys,wave
import numpy as np
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from reader import place
from build_native import Builder,append,romio,headers,write_scene

assert len(sys.argv)in(6,7),__doc__
base,source,sequence,out,target=map(Path,sys.argv[1:6]);gain=float(sys.argv[6])if len(sys.argv)>6 else 1.
out.mkdir(parents=True,exist_ok=True);b=Builder(base.read_bytes());old_code=bytes(b.code)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-ar','32000','-ac','2','-af','volume='+str(gain),'-c:a','pcm_s16le',str(out/'stereo.wav')],check=True)
with wave.open(str(out/'stereo.wav'),'rb')as w:
    assert w.getnchannels()==2 and w.getframerate()==32000
    pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)
length=len(pcm)//16*16;pcm=pcm[:length];assert abs(pcm.astype(float)).max()<32700
conv='/tmp/brundle-mm-ref/tools/audio/sampleconv/sampleconv';encoded=[]
for ch,name in enumerate(('left','right')):
    path=out/(name+'.wav')
    with wave.open(str(path),'wb')as w:w.setparams((1,2,32000,length,'NONE',''));w.writeframes(pcm[:,ch].astype('<i2').tobytes())
    af=path.with_suffix('.aifc');decoded=out/(name+'-decoded.wav')
    subprocess.run([conv,'vadpcm',str(path),str(af)],check=True,stdout=subprocess.DEVNULL)
    subprocess.run([conv,'pcm16',str(af),str(decoded)],check=True,stdout=subprocess.DEVNULL)
    data=af.read_bytes();chunks={};at=12
    while at<len(data):
        tag,n=unpack_from('>4sI',data,at);chunks[tag]=data[at+8:at+8+n];at+=8+n+n%2
    app=chunks[b'APPL'];order,pred=unpack_from('>2H',app,18)
    book=pack('>2I',order,pred)+app[22:];sample=chunks[b'SSND'][8:]
    with wave.open(str(decoded),'rb')as w:state=pack('>16h',*unpack_from('<16h',w.readframes(16)))
    encoded.append((sample,book,state))

e=0x132a40+32*16;off,n=unpack_from('>2I',b.code,e);ab=b.r.entries[3][2]
font=bytearray(b.r.data[ab+off:ab+off+n]);original_font=bytes(font)
assert b.code[e+12]==16 and font[0x48:0x50]==bytes(8)
# These eight bytes are verified original padding, before the first object at
# 0x50. All 16 original instrument pointers and the complete drum table remain.
payload=bytearray();sample_offsets=[]
for sample,book,state in encoded:sample_offsets.append(append(payload,sample,16))
font_start=(len(payload)+15)&~15;payload.extend(bytes(font_start-len(payload)))
sample_headers=[]
for ch,(sample,book,state)in enumerate(encoded):
    bo=append(font,book,16);lo=append(font,pack('>4I',0,length,0xffffffff,length)+state,16)
    so=append(font,bytes(16),16);ins=append(font,bytes(32),16);env=append(font,pack('>6h',1,32700,1000,32700,-1,0),4)
    pack_into('>4BIIfIfIf',font,ins,0,0,127,0xf5,env,0,0,so,1.,0,0)
    pack_into('>I',font,0x48+ch*4,ins);sample_headers.append((so,lo,bo))
font.extend(bytes(-len(font)%16));payload.extend(font)
seq_start=append(payload,sequence.read_bytes(),16);payload.extend(bytes(-len(payload)%16))
place(b,1585,payload,compress=False);physical=b.r.entries[1585][2]
for ch,((sample,book,state),(so,lo,bo))in enumerate(zip(encoded,sample_headers)):
    pack_into('>4I',font,so,0x08000000|len(sample),physical+sample_offsets[ch],lo,bo)
payload[font_start:font_start+len(font)]=font
place(b,1585,payload,grow=False,compress=False)
pack_into('>2I',b.code,e,physical+font_start-ab,len(font));b.code[e+12]=18
seqentry=0x132ef0+104*16
pack_into('>2I',b.code,seqentry,physical+seq_start-b.r.entries[4][2],len(sequence.read_bytes()))
fontbase=0x132cd0;p=fontbase+unpack_from('>H',b.code,fontbase+104*2)[0]
assert b.code[p:p+3]==bytes([2,32,3])
for j in range(128):
    if j==104:continue
    start=fontbase+unpack_from('>H',b.code,fontbase+j*2)[0];end=start+1+b.code[start]
    assert end<=p or start>=p+3
b.code[p]=1 # Private list now selects only font 32; original padding is retained.
# Indoor music mode (ambience 0x13) prevents the outdoor 17:10 BGM fade.
# Previously 0xff made the house silent after the early-evening transition.
scene=bytearray(b.r.read(1305));ambience_changes=[]
for at,cmd,n,pointer in headers(scene,2):
    if cmd==0x15:
        assert scene[at+6:at+8]==bytes([0xff,104])
        scene[at+6]=0x13;ambience_changes.append(at+6)
assert ambience_changes
write_scene(b,0x27,place(b,1305,scene,grow=False))
sceneentry=0x11e980+0x27*16
allowed=[(sceneentry,sceneentry+8),(e,e+8),(e+12,e+13),(seqentry,seqentry+8),(p,p+1)]
assert all(a==z or any(x<=i<y for x,y in allowed)for i,(a,z)in enumerate(zip(old_code,b.code)))
assert font[:0x48]==original_font[:0x48] and font[0x50:len(original_font)]==original_font[0x50:]
place(b,49,b.code,grow=False);romio.repair_checksum(b.r.data)
before=Builder(base.read_bytes())
for i,(x,y)in enumerate(zip(before.r.entries,b.r.entries)):
    if i in(2,49,1305,1585):continue
    assert x==y,(i,'DMA entry')
    if x[2]in(0,0xffffffff):continue
    end=x[3]or x[2]+x[1]-x[0]
    assert before.r.data[x[2]:end]==b.r.data[x[2]:end],(i,'data')
with target.open('wb')as f:
    for at in range(0,len(b.r.data),65536):
        chunk=b.r.data[at:at+65536]
        if any(chunk):f.write(chunk)
        else:f.seek(len(chunk),1)
    f.truncate(len(b.r.data))
report={'sourceROM_SHA256':hashlib.sha256(base.read_bytes()).hexdigest(),'ROM_SHA256':hashlib.sha256(b.r.data).hexdigest(),'scoreSeconds':length/32000,'loopSamples':length,'streamingNotes':2,'sampleRate':32000,'nativeMasterVolume':127,'sourceGain':gain,'newFont32Programs':[16,17],'font32Original16InstrumentsAndAllDrumsPreserved':True,'completeFont3LaboratoryAndBullWormDataUnchanged':True,'allOtherDMAFilesAndQuestDataUnchanged':True,'changedDMA':[2,49,1305,1585],'indoorMusicModeNoEveningFade':True,'coreWhitelist':allowed,'sampleBytes':[len(x[0])for x in encoded],'sequencePhysical':physical+seq_start,'payloadPhysical':physical,'payloadBytes':len(payload)}
(out/'install.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
