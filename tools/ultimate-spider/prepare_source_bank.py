"""Build MM-only wave replacements. Arguments: decoded MM sample folder, output.
The original SSEQ bank supplies control envelopes only.
"""
import json,struct,math,sys,subprocess
from pathlib import Path
import numpy as np
root,out=map(Path,sys.argv[1:3]);choir='--choir'in sys.argv[3:];ensemble='--ensemble'in sys.argv[3:]or choir;tight='--tight-attacks'in sys.argv[3:]or ensemble;out.mkdir(parents=True,exist_ok=True);inst={f'{i["font"]}:{i["program"]}':i for i in json.loads((root/'instruments.json').read_text())};samples=json.loads((root/'samples.json').read_text());waves=[];regions={};seen={}
components={
 12:[('8:5',.55,0,0),('19:3',.25,0,0),('3:6',.20,-12,0)],
 23:[('32:12',.40,0,0),('3:5',.35,12,0),('3:11',.25,0,.025)],
 6:[('3:5',.50,0,0),('3:6',.25,0,0),('3:11',.25,0,.025)],
 4:[('3:8',.45,12,0),('26:3',.35,0,.12),('3:13',.20,24,0)],
 1:[('10:3',.50,0,.015),('3:11',.25,12,.025),('19:1',.25,12,0)],
 35:[('3:11',.55,12,0),('21:12',.45,12,0)]}
if choir:components[35]=[('21:12',.85,0,0),('3:11',.15,12,0)]
if '--low-choir'in sys.argv:components[8]=[('21:12',.85,-12,0),('22:2',.15,0,0)]
pcm={}
def mm_wave(patch,pitch,seek):
 r=next((x for x in inst[patch]['regions']if x['range'][0]<=pitch<=x['range'][1]),inst[patch]['regions'][0]);s=samples[r['sample']]
 if r['sample']not in pcm:pcm[r['sample']]=np.load(root/f'{r["sample"]}.npy').astype(float)/32768
 x=pcm[r['sample']];phase=(np.arange(64000)+seek*32000)*r['tuning']*2**((pitch-60)/12)
 if s['looped']:phase=np.where(phase>=s['loop_end'],s['loop_start']+(phase-s['loop_start'])%(s['loop_end']-s['loop_start']),phase)
 return np.interp(phase,np.arange(len(x)),x,left=0,right=0)
def section_wave(program,key):
 y=np.zeros(64000)
 for patch,weight,transpose,seek in components[program]:
  x=mm_wave(patch,key+transpose,seek);active=max(np.sqrt(np.mean(x[:8000]**2)),1e-8);y+=x/active*weight
 # Composite instruments keep the original sequencer's single voice and ADSR.
 y*=.12/max(np.sqrt(np.mean(y[:8000]**2)),1e-8);y*=min(1,.85/max(abs(y).max(),1e-8))
 # Join a sustained one-second section without a discontinuity at its boundary.
 fade=1280;t=np.linspace(0,1,fade);y[-fade:]=y[-fade:]*(1-t)+y[32000-fade:32000]*t;y[:32]*=np.linspace(0,1,32)
 return np.round(np.clip(y,-1,32767/32768)*32768).astype('<i2')
tom=None
if tight:
 from scipy.io import wavfile
 r=inst['32:138']['regions'][0];s=samples[r['sample']];a=np.load(root/f'{r["sample"]}.npy').astype(float)[:s['loop_end']]/32768
 # Tune the MM tom without speeding its 268 ms body into a tiny 70 ms click.
 phase=np.arange(math.ceil(len(a)/r['tuning']))*r['tuning'];x=np.interp(phase,np.arange(len(a)),a,left=0,right=0)
 wavfile.write(out/'tom-input.wav',32000,x.astype(np.float32));subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'tom-input.wav'),'-af','rubberband=pitch=3.82:tempo=0.72','-c:a','pcm_f32le',str(out/'tom.wav')],check=True)
 _,x=wavfile.read(out/'tom.wav');tom=np.round(np.clip(x,-1,32767/32768)*32768).astype('<i2')
roles={12:('19:3',0),23:('32:12',0),6:('3:5',0),4:('26:3',0),8:('22:2',0),1:('10:3',0),35:('21:12',12),7:('32:138',0)}
for program,(patch,transpose)in roles.items():
 rows=[]
 for key in range(128):
  if ensemble and program in components:
   rootnote=(48 if key<54 else 60)if program==12 else(60 if key<72 else 72);k=('section',program,rootnote)
   if k not in seen:seen[k]=len(waves);a=section_wave(program,rootnote);waves.append((1,round(33513982/(2*32000)),32000,len(a),a))
   rows.append((seen[k],rootnote));continue
  rootnote=60;factor=2**(transpose/12);actual=patch
  if program==7:
   actual={60:'32:138',61:'32:144',62:'32:166'}.get(key,'32:138');rootnote=key;factor=3.82 if key==60 else 1
  i=inst[actual];r=next((r for r in i['regions']if r['range'][0]<=key<=r['range'][1]),i['regions'][0]);s=samples[r['sample']];timer=round(33513982/(2*32000*r['tuning']*factor));seek=.12 if program==4 else .015 if program==1 else 0;offset=round(seek*32000*r['tuning']*2**((key-60)/12))if tight else 0;k=(r['sample'],timer,offset)
  if tight and program==7 and key==60:timer=round(33513982/(2*32000));k=('stretched-MM-tom',timer,0)
  if k not in seen:
   seen[k]=len(waves);a=np.load(root/f'{r["sample"]}.npy');a=a[:s['loop_end']].astype('<i2');assert 0<timer<65536
   if offset:
    offset=min(offset,s['loop_start']-32 if s['looped']else len(a)-32);a=a[offset:].copy();fade=min(len(a),max(1,round(.001*32000*r['tuning']*2**((key-60)/12))));a[:fade]=np.round(a[:fade]*np.linspace(0,1,fade))
   if tight and program==7 and key==60:a=tom.copy()
   waves.append((int(s['looped']),timer,max(0,s['loop_start']-offset)if s['looped']else 0,len(a),a))
  rows.append((seen[k],rootnote))
 regions[program]=rows
with(out/'MM-bank.bin').open('wb')as f:
 f.write(struct.pack('<I',len(waves)))
 for loop,timer,start,end,a in waves:f.write(struct.pack('<5I',loop,timer,start,end,len(a)));f.write(a.tobytes())
 f.write(struct.pack('<I',len(regions)))
 for p,rows in regions.items():f.write(struct.pack('<I',p));f.write(b''.join(struct.pack('<2I',*r)for r in rows))
(out/'mapping.json').write_text(json.dumps({'roles':roles,'nativeSourceSSEQUsed':True,'nativeSourceEnvelopesPanningAndVoiceAllocation':True,'allWaveformsFromMM':True,'DSWaveformsAudible':False,'waveCount':len(waves),'tightAttackRefinement':tight,'metallicFigureSamplePrefixSkippedSeconds':.12 if tight else 0,'upperFigureSamplePrefixSkippedSeconds':.015 if tight else 0,'tomPitchRaisedWithoutShorteningBody':tight,'tomStretchTempo':.72 if tight else None,'ensembleOrchestration':ensemble,'ensembleComponents':components if ensemble else None,'choirVariant':choir,'lowChoirVariant':'--low-choir'in sys.argv,'newComposedMelodies':0},indent=2));print('prepared',len(waves),'MM waves')
