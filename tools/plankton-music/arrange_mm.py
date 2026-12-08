"""Revoice the verified laboratory MIDI using native PAL MM soundfont 3.
Input decoded native samples are made by mm_samples.py; no DS samples are used.
"""
import argparse,json,math,struct,hashlib,sys
from pathlib import Path
import mido,numpy as np
from extract_ds import chunk,listchunk,name,gen

def main():
 ap=argparse.ArgumentParser();ap.add_argument('decoded',type=Path);ap.add_argument('midi',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
 allinst=json.loads((args.decoded/'instruments.json').read_text());source_samples=json.loads((args.decoded/'samples.json').read_text());insts=[i for i in allinst if i['font']==3]
 required=sorted({r['sample']for i in insts for r in i['regions']});sid={n:i for i,n in enumerate(required)};data=[];shdr=[]
 for n in required:
  sample=source_samples[n];pcm=np.load(args.decoded/(str(n)+'.npy'));start=len(data);length=max(sample['loop_end'],1);pcm=pcm[:length];assert len(pcm)==length;data.extend(pcm.tolist());end=len(data);data.extend([0]*46)
  shdr.append(struct.pack('<20sIIIIIBbHH',name(f'MM3 sample {n}'),start,end,start+sample['loop_start'],start+sample['loop_end'],32000,60,0,0,1))
 shdr.append(struct.pack('<20sIIIIIBbHH',name('EOS'),len(data),len(data),len(data),len(data),32000,0,0,0,1));phdr=[];pbag=[];pgen=[];ihdr=[];ibag=[];igen=[];zones=0
 for idx,inst in enumerate(insts):
  phdr.append(struct.pack('<20sHHHIII',name(f'MM3 instrument {inst["program"]}'),inst['program'],0,len(pbag),0,0,0));pbag.append(struct.pack('<HH',len(pgen),0));pgen.append(gen(41,idx));ihdr.append(struct.pack('<20sH',name(f'MM3 inst {inst["program"]}'),zones))
  for reg in inst['regions']:
   sm=source_samples[reg['sample']];cents=1200*math.log2(reg['tuning']);coarse=round(cents/100);fine=round(cents-100*coarse);assert -120<=coarse<=120
   ibag.append(struct.pack('<HH',len(igen),0));lo,hi=reg['range'];igen.extend([gen(43,lo|(hi<<8)),gen(58,60),gen(51,coarse),gen(52,fine),gen(54,1 if sm['looped']else 0),gen(34,-10800),gen(36,-12000),gen(37,0),gen(38,-4000),gen(53,sid[reg['sample']])]);zones+=1
 phdr.append(struct.pack('<20sHHHIII',name('EOP'),0,0,len(pbag),0,0,0));pbag.append(struct.pack('<HH',len(pgen),0));pgen.append(gen(0,0));ihdr.append(struct.pack('<20sH',name('EOI'),zones));ibag.append(struct.pack('<HH',len(igen),0));igen.append(gen(0,0))
 info=listchunk(b'INFO',chunk(b'ifil',struct.pack('<HH',2,1))+chunk(b'isng',b'EMU8000\0')+chunk(b'INAM',b'Majoras Mask PAL native music soundfont 3\0'))
 sdta=listchunk(b'sdta',chunk(b'smpl',struct.pack(f'<{len(data)}h',*data)))
 pdta=listchunk(b'pdta',b''.join(chunk(tag,payload)for tag,payload in [(b'phdr',b''.join(phdr)),(b'pbag',b''.join(pbag)),(b'pmod',bytes(10)),(b'pgen',b''.join(pgen)),(b'inst',b''.join(ihdr)),(b'ibag',b''.join(ibag)),(b'imod',bytes(10)),(b'igen',b''.join(igen)),(b'shdr',b''.join(shdr))]))
 sfpath=out/'Majoras-Mask-Musikbank-3.sf2';sfpath.write_bytes(chunk(b'RIFF',b'sfbk'+info+sdta+pdta))
 mapping={13:15,1:8,12:1,37:2,35:0,4:10};m=mido.MidiFile(args.midi);original_events=[(i,x.type,x.time,getattr(x,'note',None),getattr(x,'velocity',None))for i,t in enumerate(m.tracks)for x in t if x.type in ['note_on','note_off']]
 for track in m.tracks:
  for x in track:
   if x.type=='program_change':x.program=mapping[x.program]
 path=out/'Brundle-Labor-MM.mid';m.save(path)
 check=mido.MidiFile(path);mapped_events=[(i,x.type,x.time,getattr(x,'note',None),getattr(x,'velocity',None))for i,t in enumerate(check.tracks)for x in t if x.type in ['note_on','note_off']];assert original_events==mapped_events
 report={'original_midi_sha256':hashlib.sha256(args.midi.read_bytes()).hexdigest(),'source_mm_rom_sha256':'f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297','native_soundfont_id':3,'native_soundfont_code_table_offset':'0x132A30','native_samplebank_table_offset':'0x1336F0','sample_source':'Original MM PAL Rev 1 audiobank/audiotable; VADPCM decoded with original predictor books','sf2_sample_count':len(required),'sf2_program_count':len(insts),'ds_to_mm_programs':mapping,'note_events_and_delta_times_unchanged':True,'note_count':sum(x.type=='note_on'for t in check.tracks for x in t),'loop_seconds':32,'loop_ticks':3072,'tempo_bpm':120,'preview_only':True,'native_lab_scene_integration':False,'sf2_envelope_note':'Simple audition envelopes; not a bit-exact emulation of MM ADSR and reverb.'}
 (out/'MM-Instrumentzuordnung.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
