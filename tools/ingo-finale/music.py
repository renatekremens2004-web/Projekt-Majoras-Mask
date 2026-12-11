"""Private MM-only Hypnotic Highway stream. No existing score is replaced."""
from pathlib import Path
from struct import pack,pack_into,unpack_from
import subprocess,wave
import numpy as np
import sys
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'brundle-labor'),str(T/'layton')]
from build_native import append,add_dma
from reader import place

def install(b,source,out):
    out.mkdir(parents=True,exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-ar','32000','-ac','2','-c:a','pcm_s16le',str(out/'stereo.wav')],check=True)
    with wave.open(str(out/'stereo.wav'),'rb')as w:pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)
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
        with wave.open(str(decoded),'rb')as w:state=pack('>16h',*unpack_from('<16h',w.readframes(16)))
        encoded.append((chunks[b'SSND'][8:],pack('>2I',order,pred)+app[22:],state))
    template=Path('/tmp/spider-v11/stream.mus').read_text().replace('instr 16','instr 3').replace('instr 17','instr 4')
    (out/'stream.mus').write_text(template)
    subprocess.run(['/tmp/layton/seq64/seq64_console','--in='+str(out/'stream.mus'),'--out='+str(out/'stream.aseq'),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=subprocess.DEVNULL)
    e=0x132a40+11*16;off,n=unpack_from('>2I',b.code,e);ab=b.r.entries[3][2]
    font=bytearray(b.r.data[ab+off:ab+off+n]);original=bytes(font)
    assert b.code[e+12]==10 and font[20:28]==bytes(8)
    payload=bytearray();positions=[append(payload,sample,16)for sample,book,state in encoded]
    font_start=append(payload,b'',16);headers=[]
    for ch,(sample,book,state)in enumerate(encoded):
        bo=append(font,book,16);lo=append(font,pack('>4I',0,length,0xffffffff,length)+state,16)
        so=append(font,bytes(16),16);ins=append(font,bytes(32),16);env=append(font,pack('>6h',1,32700,1000,32700,-1,0),4)
        pack_into('>4BIIfIfIf',font,ins,0,0,127,0xf5,env,0,0,so,1.,0,0)
        pack_into('>I',font,20+ch*4,ins);headers.append((so,lo,bo))
    font.extend(bytes(-len(font)%16));payload.extend(font)
    seq_start=append(payload,(out/'stream.aseq').read_bytes(),16);payload.extend(bytes(-len(payload)%16))
    # The old portrait archive is already deleted: its replacement is DMA 30.
    # Its historical constants are used only to compute a buffer size.
    slot=29;assert b.r.entries[slot][2:]==(0xffffffff,0xffffffff)
    place(b,slot,payload,compress=False);physical=b.r.entries[slot][2]
    for ch,((sample,book,state),(so,lo,bo))in enumerate(zip(encoded,headers)):
        pack_into('>4I',font,so,0x08000000|len(sample),physical+positions[ch],lo,bo)
    payload[font_start:font_start+len(font)]=font;place(b,slot,payload,grow=False,compress=False)
    pack_into('>2I',b.code,e,physical+font_start-ab,len(font))
    assert font[:20]==original[:20] and font[28:len(original)]==original[28:]
    fb=0x132cd0;private=0x132ed8;assert b.code[private:private+2]==bytes(2)
    for j in range(128):
        p=fb+unpack_from('>H',b.code,fb+2*j)[0];assert p+1+b.code[p]<=private or p>=private+2
    b.code[private:private+2]=bytes([1,11])
    # AudioLoad_InitTable relocates sequence rows at boot. This runtime
    # override must therefore use an absolute cartridge address.
    return {'sequenceOffset':physical+seq_start,
            'sequenceBytes':len((out/'stream.aseq').read_bytes()),'privateFontList':private-fb,
            'DMA':slot,'samples':length,'seconds':length/32000,'font':11,'newPrograms':[3,4],
            'existingInstrumentsPreserved':True,'existingSequenceRowsUnchanged':True}
