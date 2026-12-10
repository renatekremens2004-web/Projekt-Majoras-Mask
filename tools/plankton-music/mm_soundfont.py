"""Build an audition SF2 from mm_samples.py output; patches.json retains native IDs."""
import argparse,json,math,struct,hashlib,sys
from pathlib import Path
import mido,numpy as np
from extract_ds import chunk,listchunk,name,gen

def main():
 ap=argparse.ArgumentParser();ap.add_argument('decoded',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True)
 allinst=json.loads((args.decoded/'instruments.json').read_text());source_samples=json.loads((args.decoded/'samples.json').read_text());insts=allinst
 required=sorted({r['sample']for i in insts for r in i['regions']});sid={n:i for i,n in enumerate(required)};data=[];shdr=[]
 for n in required:
  sample=source_samples[n];pcm=np.load(args.decoded/(str(n)+'.npy'));start=len(data);length=max(sample['loop_end'],1);pcm=pcm[:length];assert len(pcm)==length;data.extend(pcm.tolist());end=len(data);data.extend([0]*46)
  shdr.append(struct.pack('<20sIIIIIBbHH',name(f'MM3 sample {n}'),start,end,start+sample['loop_start'],start+sample['loop_end'],32000,60,0,0,1))
 shdr.append(struct.pack('<20sIIIIIBbHH',name('EOS'),len(data),len(data),len(data),len(data),32000,0,0,0,1));phdr=[];pbag=[];pgen=[];ihdr=[];ibag=[];igen=[];zones=0
 for idx,inst in enumerate(insts):
  phdr.append(struct.pack('<20sHHHIII',name(f'MM{inst["font"]}:{inst["program"]}'),idx,0,len(pbag),0,0,0));pbag.append(struct.pack('<HH',len(pgen),0));pgen.append(gen(41,idx));ihdr.append(struct.pack('<20sH',name(f'MM{inst["font"]}:{inst["program"]}'),zones))
  for reg in inst['regions']:
   sm=source_samples[reg['sample']];cents=1200*math.log2(reg['tuning']);coarse=round(cents/100);fine=round(cents-100*coarse);assert -120<=coarse<=120
   ibag.append(struct.pack('<HH',len(igen),0));lo,hi=reg['range'];igen.extend([gen(43,lo|(hi<<8)),gen(58,60),gen(51,coarse),gen(52,fine),gen(54,1 if sm['looped']else 0),gen(34,-10800),gen(36,-12000),gen(37,0),gen(38,-4000),gen(53,sid[reg['sample']])]);zones+=1
 phdr.append(struct.pack('<20sHHHIII',name('EOP'),0,0,len(pbag),0,0,0));pbag.append(struct.pack('<HH',len(pgen),0));pgen.append(gen(0,0));ihdr.append(struct.pack('<20sH',name('EOI'),zones));ibag.append(struct.pack('<HH',len(igen),0));igen.append(gen(0,0))
 info=listchunk(b'INFO',chunk(b'ifil',struct.pack('<HH',2,1))+chunk(b'isng',b'EMU8000\0')+chunk(b'INAM',b'Majoras Mask PAL selected original samples\0\0'))
 sdta=listchunk(b'sdta',chunk(b'smpl',struct.pack(f'<{len(data)}h',*data)))
 pdta=listchunk(b'pdta',b''.join(chunk(tag,payload)for tag,payload in [(b'phdr',b''.join(phdr)),(b'pbag',b''.join(pbag)),(b'pmod',bytes(10)),(b'pgen',b''.join(pgen)),(b'inst',b''.join(ihdr)),(b'ibag',b''.join(ibag)),(b'imod',bytes(10)),(b'igen',b''.join(igen)),(b'shdr',b''.join(shdr))]))
 (out/'patches.json').write_text(json.dumps({f'{i["font"]}:{i["program"]}':n for n,i in enumerate(insts)},indent=2));sfpath=out/'MM-Auswahl.sf2';sfpath.write_bytes(chunk(b'RIFF',b'sfbk'+info+sdta+pdta))
 print(sfpath)

if __name__=='__main__':main()
