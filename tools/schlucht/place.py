"""The Place, two MIDI tracks performed with decoded PAL samples."""
import json
from pathlib import Path
from struct import pack, pack_into, unpack_from as u
import subprocess
import sys
import mido
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt, fftconvolve
from install import HERE, append
sys.path.insert(0,str(HERE.parent/'ultimate-spider'))
from stream import encode_channels

RATE = 32000
TICK = 0.631578/120

def render(midi, decoded, wav):
    song = mido.MidiFile(midi)
    assert song.ticks_per_beat == 120
    samples = json.loads((decoded/'samples.json').read_text())
    instruments = json.loads((decoded/'instruments.json').read_text())
    # Both halves contain the same notes. Render both parts; wrap their tails.
    n = round(12960*TICK*RATE/16)*16
    mix = np.zeros((n,2))
    def voice(key, note, t, cents):
        inst = next(i for i in instruments if (i['font'],i['program'])==key)
        reg = next(r for r in inst['regions'] if r['range'][0]<=note<=r['range'][1])
        s = samples[reg['sample']]
        pcm = np.load(decoded/(str(s['id'])+'.npy')).astype(float)
        pos = t*RATE*reg['tuning']*2**((note-60+cents/100)/12)
        a,b = s['loop_start'],s['loop_end']
        if s['looped']:
            pos = np.where(pos>=b,a+(pos-a)%(b-a),pos)
        pcm = np.interp(pos,np.arange(len(pcm)),pcm,right=0)
        return pcm/max(1e-8,np.max(np.abs(pcm)))
    for k,track in enumerate(song.tracks[1:]):
        controls = {7:[(0,100)],10:[(0,64)],11:[(0,127)]}
        events,down,clock = [],{},0
        for e in track:
            clock += e.time
            if e.type=='control_change' and e.control in controls:
                controls[e.control].append((clock,e.value))
            if e.type=='note_on' and e.velocity:
                down.setdefault(e.note,[]).append((clock,e.velocity))
            elif e.type in ('note_off','note_on'):
                at,vel=down[e.note].pop(0)
                events.append((at,clock-at,e.note,vel))
        assert len(events)==208 and not any(down.values())
        part=np.zeros(n)
        for start,duration,note,vel in events:
            dur=duration*TICK
            t=np.arange(round((dur+1.65)*RATE))/RATE
            # Choir with a thin, higher reflection. Keep the low voicing audible.
            a=voice((21,12),note+12,t,5 if k else -3)
            b=voice((8,13),note+(12 if k else 0),t, -8 if k else 0)
            env=(1-np.exp(-t/0.042))*np.exp(-t*.52-np.maximum(0,t-dur)*3.9)
            phrase=(a*.76+b*.32)*env*(vel/127)**1.4
            i=round((start*TICK+k*.041)*RATE)%n
            m=min(n-i,len(t))
            part[i:i+m]+=phrase[:m]
            part[:len(t)-m]+=phrase[m:]
        def cc(c):
            x,y=zip(*controls[c])
            return np.interp(np.arange(n)/(TICK*RATE),x,y)/127
        pan=cc(10)*np.pi/2
        mix+=(part*cc(7)*cc(11))[:,None]*np.column_stack([np.cos(pan),np.sin(pan)])
    # Circular reflections keep the loop continuous, including late releases.
    for ch in range(2):
        t=np.arange(3*RATE)/RATE
        tail=np.random.default_rng(ch).normal(size=len(t))*np.exp(-2.2*t)
        tail[:1100]=0
        tail=sosfilt(butter(2,3400,fs=RATE,output='sos'),tail)
        wet=fftconvolve(mix[:,ch],tail/np.linalg.norm(tail))
        wet[:len(wet)-n]+=wet[n:]
        mix[:,ch]+=wet[:n]*.5+np.roll(mix[:,ch],round(RATE*(.317+ch*.114)))*.21
    mix=sosfilt(butter(2,39,fs=RATE,btype='highpass',output='sos'),np.vstack((mix[-RATE:],mix)),axis=0)[RATE:]
    mix=np.tanh(1.48*mix/np.max(np.abs(mix)))
    write(wav,RATE,np.round(mix*31300).astype('<i2'))


def soundtrack(b,wav,out):
    length,enc=encode_channels(wav,out)
    physical=0x06000000
    e=0x132a40+26*16
    off,n=u('>II',b.code,e)
    ab=b.r.entries[3][2]
    font=bytearray(b.r.data[ab+off:ab+off+n])
    assert b.code[e+12]==4 and not any(font[24:32])
    assert b.code[0x132cd0+0x177:0x132cd0+0x179]==bytes([1,26])
    payload=bytearray()
    for j,(sample,book,state) in enumerate(enc):
        address=physical+append(payload,sample,16)
        bo=append(font,book,16)
        lo=append(font,pack('>4I',0,length,0xffffffff,length)+state,16)
        so=append(font,pack('>4I',0x08000000|len(sample),address,lo,bo),16)
        env=append(font,pack('>6h',1,32700,1000,32700,-1,0))
        ins=append(font,pack('>4BIIfIfIf',0,0,127,245,env,0,0,so,1.,0,0),16)
        pack_into('>I',font,24+4*j,ins)
    font.extend(bytes(-len(font)%16))
    fs=append(payload,font,16)
    pack_into('>II',b.code,e,physical+fs-ab,len(font))
    b.code[e+12]=6
    template=(HERE.parent/'patrick/stream.mus').read_text()
    (out/'stream.mus').write_text(template.replace('instr 16','instr 4').replace('instr 17','instr 5').replace('cvol 127','cvol 108'))
    subprocess.run(['/tmp/layton/seq64/seq64_console','--in='+str(out/'stream.mus'),'--out='+str(out/'stream.aseq'),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=subprocess.DEVNULL)
    seq=(out/'stream.aseq').read_bytes()
    sq=append(payload,seq,16)
    assert not any(b.source[physical:physical+len(payload)])
    b.r.data[physical:physical+len(payload)]=payload
    return physical+sq,len(seq)

if __name__=='__main__':
    render(*map(Path,sys.argv[1:]))
