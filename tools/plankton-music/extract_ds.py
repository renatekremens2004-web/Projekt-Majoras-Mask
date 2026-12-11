"""Extract the named laboratory theme from the supplied NDS ROM.
Requires ndspy 4.2.0 and mido 1.3.3. No audio-to-MIDI transcription.
"""
import argparse,collections,hashlib,json,math,struct
from pathlib import Path
import mido
from ndspy import soundArchive,soundSequence as ss,soundBank as sb

# Nitro E0 modulation delay is uint16. ndspy 4.2.0 incorrectly gives it a
# one-byte payload, desynchronizing subsequent notes. Correct it locally.
class ModulationDelay(ss.SequenceEvent):
    dataLength=3
    @classmethod
    def fromData(cls,t,data,startOffset=0):
        event=cls(t);event.value=int.from_bytes(data[startOffset+1:startOffset+3],'little');return event
ss._EVENT_TYPES[0xe0]=ModulationDelay

def export_midi(seq,path,require_loop=True):
    seq.parse();events=seq.events;indices={id(e):i for i,e in enumerate(events)}
    starts={0:0};starts.update({e.trackNumber:indices[id(e.firstEvent)]for e in events if e.type==0x93})
    mid=mido.MidiFile(type=1,ticks_per_beat=48);conductor=[(0,mido.MetaMessage('track_name',name='Original DS tempo / loop'))];reports=[]
    for number,start in sorted(starts.items()):
        messages=[(0,mido.MetaMessage('track_name',name=f'DS voice {number+1}'))];pc=start;t=0;stack=[];first_times={};wait=True;transpose=0;notes=0;programs=set();controls=collections.Counter();loop=None;program=0
        def add(msg,tick=None):messages.append((t if tick is None else tick,msg))
        for step in range(100000):
            first_times.setdefault(pc,t);e=events[pc];op=e.type;pc+=1
            if op<128:
                pitch=e.pitch+transpose;assert 0<=pitch<=127
                add(mido.Message('note_on',channel=number,note=pitch,velocity=e.velocity));add(mido.Message('note_off',channel=number,note=pitch,velocity=0),t+max(1,e.duration));notes+=1
                if wait:t+=e.duration
            elif op==0x80:t+=e.duration
            elif op==0x81:
                assert e.bankID==0;program=e.instrumentID;programs.add(program);add(mido.Message('program_change',channel=number,program=program))
            elif op==0x93:pass # Track declarations are started separately at tick zero.
            elif op==0x94:
                dest=indices[id(e.destination)];assert dest in first_times
                loop=[first_times[dest],t];break
            elif op==0x95:stack.append(pc);pc=indices[id(e.destination)]
            elif op==0xfd:assert stack;pc=stack.pop()
            elif op==0xff:break
            elif op==0xe1:conductor.append((t,mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(e.value))))
            elif op==0xfe:pass
            elif op==0xc7:wait=bool(e.value)
            elif op==0xc3:transpose=e.value if e.value<128 else e.value-256
            elif op in [0xc0,0xc1,0xd5]:add(mido.Message('control_change',channel=number,control={0xc0:10,0xc1:7,0xd5:11}[op],value=e.value))
            elif op==0xc4:
                value=e.value if e.value<128 else e.value-256;add(mido.Message('pitchwheel',channel=number,pitch=max(-8192,min(8191,value*128))))
            elif op==0xc5:
                for cc,v in [(101,0),(100,0),(6,e.value),(38,0),(101,127),(100,127)]:add(mido.Message('control_change',channel=number,control=cc,value=v))
            elif op in [0xca,0xcb,0xcc,0xcd,0xe0,0xc6]:
                # DS modulation and voice priority have no exact portable SMF
                # equivalent. Preserve commands as timestamped metadata.
                controls[hex(op)]+=1;add(mido.MetaMessage('text',text=f'NITRO {op:02X} {e.value}'))
            else:raise ValueError(f'Unsupported command {op:02x} in track {number}')
        else:raise ValueError('Sequence execution did not terminate')
        assert not stack
        assert loop is None or loop[1]>loop[0]
        assert not require_loop or loop is not None
        last=max([t]+[tick for tick,msg in messages]);messages.append((last,mido.MetaMessage('end_of_track')))
        mid.tracks.append(to_track(messages));reports.append({'voice':number,'note_count':notes,'programs':sorted(programs),'loop_ticks':loop,'end_tick_with_note_tails':last,'source_modulation_commands_preserved_as_text':dict(controls)})
    loops={None if r['loop_ticks'] is None else tuple(r['loop_ticks'])for r in reports};assert len(loops)==1,loops
    common=next(iter(loops))
    if common is not None:
        a,z=common;conductor.extend([(a,mido.MetaMessage('marker',text='loopStart')),(z,mido.MetaMessage('marker',text='loopEnd')),(z,mido.MetaMessage('end_of_track'))])
    else:
        z=max(r['end_tick_with_note_tails']for r in reports);conductor.append((z,mido.MetaMessage('end_of_track')))
    mid.tracks.insert(0,to_track(conductor));mid.save(path)
    reopened=mido.MidiFile(path);on=sum(m.type=='note_on'and m.velocity>0 for tr in reopened.tracks for m in tr);off=sum(m.type=='note_off'for tr in reopened.tracks for m in tr)
    assert on==off==sum(r['note_count']for r in reports)
    return {'midi_type':1,'ticks_per_quarter_note':48,'voices':reports,'note_count':on,'note_off_count':off,'duration_seconds':reopened.length,'loop_ticks':list(common)if common is not None else None,'midi_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'modulation_limit':'DS LFO commands are retained as timestamped text; portable MIDI playback does not reproduce the Nitro LFO exactly.'}

def to_track(events):
    events=sorted(enumerate(events),key=lambda p:(p[1][0],0 if p[1][1].type=='note_off'else 1,p[0]));track=mido.MidiTrack();prev=0
    for _,(tick,msg)in events:track.append(msg.copy(time=tick-prev));prev=tick
    return track

def chunk(tag,payload):return tag+struct.pack('<I',len(payload))+payload+(b'\0'if len(payload)&1 else b'')
def listchunk(tag,payload):return chunk(b'LIST',tag+payload)
def name(s,n=20):return s.encode('ascii')[:n-1].ljust(n,b'\0')
def gen(op,value):return struct.pack('<HH',op,value&65535)
def pcm(w):
    if int(w.waveType)==0:return [v*256 for v in struct.unpack(f'<{len(w.data)}b',w.data)],w.loopOffset*4
    if int(w.waveType)==1:return list(struct.unpack(f'<{len(w.data)//2}h',w.data)),w.loopOffset*2
    assert int(w.waveType)==2
    steps=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
    changes=[-1,-1,-1,-1,2,4,6,8];predictor=struct.unpack_from('<h',w.data)[0];index=w.data[2]&127;assert index<=88;decoded=[predictor]
    for value in w.data[4:w.totalLength*4]:
        for nibble in [value&15,value>>4]:
            step=steps[index];diff=(step>>3)+(step>>2 if nibble&1 else 0)+(step>>1 if nibble&2 else 0)+(step if nibble&4 else 0)
            predictor=max(-32767,predictor-diff)if nibble&8 else min(32767,predictor+diff)
            index=max(0,min(88,index+changes[nibble&7]));decoded.append(predictor)
    assert len(decoded)==(w.totalLength*4-4)*2+1
    return decoded,w.loopOffset*8-7

def export_sf2(bank,waves,path):
    # Decode original Nitro IMA-ADPCM samples (GBATEK rounding/clamping). Keep
    # root keys, key regions, loop points, sample rates and instrument numbers.
    samples=[];headers=[];sample_positions=[]
    for i,w in enumerate(waves):
        data,loop=pcm(w);start=len(samples);samples.extend(data);end=len(samples);samples.extend([0]*46)
        assert not w.isLooped or 0<=loop<len(data)
        headers.append(struct.pack('<20sIIIIIBbHH',name(f'DS sample {i}'),start,end,start+loop,end,w.sampleRate,60,0,0,1));sample_positions.append([start,end])
    headers.append(struct.pack('<20sIIIIIBbHH',name('EOS'),len(samples),len(samples),len(samples),len(samples),44100,0,0,0,1))
    phdr=[];pbag=[];pgen=[];inst=[];ibag=[];igen=[];used=[]
    def regions(instrument):
        if isinstance(instrument,sb.SingleNoteInstrument):return [(0,127,instrument.noteDefinition)]
        if isinstance(instrument,sb.RangeInstrument):return [(instrument.firstPitch+i,instrument.firstPitch+i,n)for i,n in enumerate(instrument.noteDefinitions)]
        if isinstance(instrument,sb.RegionalInstrument):
            result=[];low=0
            for r in instrument.regions:result.append((low,r.lastPitch,r.noteDefinition));low=r.lastPitch+1
            return result
        raise TypeError(type(instrument))
    zone_count=0;igen_count=0
    for program,instrument in enumerate(bank.instruments):
        if instrument is None:continue
        idx=len(inst);used.append(program);phdr.append(struct.pack('<20sHHHIII',name(f'DS instrument {program}'),program,0,len(pbag),0,0,0));pbag.append(struct.pack('<HH',len(pgen),0));pgen.append(gen(41,idx));inst.append(struct.pack('<20sH',name(f'DS instrument {program}'),zone_count))
        for lo,hi,n in regions(instrument):
            assert int(n.type)==1 and n.waveArchiveIDID==0
            w=waves[n.waveID];ibag.append(struct.pack('<HH',igen_count,0));g=[gen(43,lo|(hi<<8)),gen(58,n.pitch),gen(54,1 if w.isLooped else 0),gen(17,round((n.pan-64)*500/64)),gen(34,-12000),gen(36,-12000),gen(37,0),gen(38,-2400),gen(53,n.waveID)];igen.extend(g);igen_count+=len(g);zone_count+=1
    phdr.append(struct.pack('<20sHHHIII',name('EOP'),0,0,len(pbag),0,0,0));pbag.append(struct.pack('<HH',len(pgen),0));pgen.append(gen(0,0))
    inst.append(struct.pack('<20sH',name('EOI'),zone_count));ibag.append(struct.pack('<HH',igen_count,0));igen.append(gen(0,0))
    info=listchunk(b'INFO',chunk(b'ifil',struct.pack('<HH',2,1))+chunk(b'isng',b'EMU8000\0')+chunk(b'INAM',b'Creature from the Krusty Krab DS original samples\0'))
    sdta=listchunk(b'sdta',chunk(b'smpl',struct.pack(f'<{len(samples)}h',*samples)))
    pdta=listchunk(b'pdta',b''.join(chunk(tag,payload)for tag,payload in [(b'phdr',b''.join(phdr)),(b'pbag',b''.join(pbag)),(b'pmod',bytes(10)),(b'pgen',b''.join(pgen)),(b'inst',b''.join(inst)),(b'ibag',b''.join(ibag)),(b'imod',bytes(10)),(b'igen',b''.join(igen)),(b'shdr',b''.join(headers))]))
    path.write_bytes(chunk(b'RIFF',b'sfbk'+info+sdta+pdta))
    return {'preserved_original_samples':len(waves),'preserved_program_numbers':used,'envelope_limit':'SF2 envelopes are simplified for audition. SBNK/SWAR originals are included for exact native settings.'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('rom',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True);data=args.rom.read_bytes()
    archives=[]
    for offset in range(len(data)):
        if data[offset:offset+4]==b'SDAT':
            size=struct.unpack_from('<I',data,offset+8)[0];archive=soundArchive.SDAT(data[offset:offset+size])
            if any(n=='SEQ_Laboratory_level_theme'for n,s in archive.sequences):archives.append((offset,archive))
    assert len(archives)==1;offset,archive=archives[0];report={'source_rom_sha256':hashlib.sha256(data).hexdigest(),'sdat_rom_offset':hex(offset),'source_sequence_name':'SEQ_Laboratory_level_theme','audio_transcription':False}
    for title,filename in [('SEQ_Laboratory_level_theme','Planktons-Labor-DS'),('SEQ_Laboratory_Boss_Battle_theme','Labor-Boss-DS')]:
        seq=next(q for n,q in archive.sequences if n==title);original=seq.save()[0];(out/(filename+'.sseq')).write_bytes(original);report[filename]=export_midi(seq,out/(filename+'.mid'))
    bank=archive.banks[0][1];wave_archive=archive.waveArchives[0][1];(out/'BANK_MUSIC.sbnk').write_bytes(bank.save()[0]);(out/'WAVE_MUSIC.swar').write_bytes(wave_archive.save()[0]);report['soundfont']=export_sf2(bank,wave_archive.waves,out/'Krusty-Krab-DS.sf2')
    (out/'extraction.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
