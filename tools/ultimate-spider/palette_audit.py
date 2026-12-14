import ctypes as C,json,numpy as np
from pathlib import Path
from scipy.signal import welch
R=22050;lib=C.CDLL('libfluidsynth.so.3');P=C.c_void_p;I=C.c_int;S=C.c_char_p
D=lambda n,r,*a:(setattr(getattr(lib,n),'restype',r),setattr(getattr(lib,n),'argtypes',list(a)),getattr(lib,n))[2]
settings=D('new_fluid_settings',P)();D('fluid_settings_setnum',I,P,S,C.c_double)(settings,b'synth.sample-rate',R);setint=D('fluid_settings_setint',I,P,S,I)
for k in(b'synth.reverb.active',b'synth.chorus.active'):setint(settings,k,0)
synth=D('new_fluid_synth',P,P)(settings);load=D('fluid_synth_sfload',I,P,S,I);sel=D('fluid_synth_program_select',I,P,I,I,I,I);cc=D('fluid_synth_cc',I,P,I,I,I);on=D('fluid_synth_noteon',I,P,I,I,I);off=D('fluid_synth_noteoff',I,P,I,I);write=D('fluid_synth_write_float',I,P,I,P,I,I,P,I,I)
fonts=[('/tmp/spongebob-mm-four-v2/bank/MM-Auswahl.sf2',json.loads(Path('/tmp/spongebob-mm-four-v2/bank/patches.json').read_text())),('/tmp/jabu-video-download/assets/Planktons-Labor-Musik/Krusty-Krab-DS.sf2',{str(x):x for x in(12,23,6,7,4,8,1,35)})];features={};signals={}
for font,patches in fonts:
 fid=load(synth,font.encode(),0);assert fid>=0
 for patch,index in patches.items():
  for note in ([60,61,62]if patch=='7'else[60]):
   cc(synth,0,120,0);sel(synth,0,fid,0,index);cc(synth,0,7,127);cc(synth,0,11,127);cc(synth,0,10,64);on(synth,0,note,100);n=round(.65*R);l=np.empty(n,np.float32);r=np.empty(n,np.float32);write(synth,n,l.ctypes.data,0,1,r.ctypes.data,0,1);a=(l+r)/2;off(synth,0,note)
   f,p=welch(a,R,nperseg=2048);bounds=np.geomspace(35,10000,65);vec=np.array([p[(f>=lo)&(f<hi)].sum()for lo,hi in zip(bounds[:-1],bounds[1:])]);vec=np.sqrt(vec);vec/=max(np.linalg.norm(vec),1e-10)
   tag=patch if ':'in patch else f'DS{patch}:{note}';signals[tag]=a;features[tag]={'spectrum':vec.tolist(),'centroid':float((f*p).sum()/max(p.sum(),1e-10)),'early':float(np.sqrt(np.mean(a[:R//10]**2))),'late':float(np.sqrt(np.mean(a[R//3:]**2)))}
rank={}
for tag in features:
 if not tag.startswith('DS'):continue
 q=np.array(features[tag]['spectrum']);rank[tag]=sorted([{'MM':k,'similarity':float(q@np.array(v['spectrum'])),'centroid':v['centroid']}for k,v in features.items()if not k.startswith('DS')],key=lambda x:-x['similarity'])[:8]
Path('/tmp/ultimate-spider-v2/palette.json').write_text(json.dumps({'features':features,'closest':rank},indent=2));np.savez_compressed('/tmp/ultimate-spider-v2/palette-signals.npz',**signals)
for tag,rank in rank.items():print(tag,[(x['MM'],round(x['similarity'],2),round(x['centroid']))for x in rank[:5]])
