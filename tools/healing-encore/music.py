"""A finite, two-hand Song of Healing piano encore using native MM font19:6.

The original melody is read from the supplied cumulative ROM's vanilla sequence
0x0B. The increasingly extravagant piano figures use its own harmony and motif.
All audition sample PCM comes from that ROM's original piano, not a GM bank.
"""
from pathlib import Path
from collections import defaultdict
from struct import pack,pack_into,unpack_from as u
import argparse,ctypes as C,hashlib,json,math,subprocess,sys,wave
import mido,numpy as np
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'brundle-labor'),str(T/'layton'),str(T/'plankton-music')]
from build_native import Builder
from extract_ds import chunk,listchunk,name,gen
BPM=112;PPQ=192;NATIVE_PPQ=48;BEATS=120;END=BEATS*NATIVE_PPQ;FONT=19;PROGRAM=6
CHANNELS={0:('Melody',0,114,70,10),1:('Melody octaves',0,93,76,10),2:('Treble filigree',0,84,78,8),3:('Bass octaves',1,120,51,9),4:('Left-hand arpeggios',1,103,54,8),5:('Final rolled chord',0,103,74,9)}

def pairs(track,ppq):
 t=0;q=defaultdict(list);out=[]
 for e in track:
  t+=e.time
  if e.type=='note_on'and e.velocity:q[e.note].append((t,e.velocity))
  elif e.type=='note_off'or(e.type=='note_on'and not e.velocity):
   if q[e.note]:a,v=q[e.note].pop(0);out.append((a/ppq,t/ppq,e.note,v))
 assert not any(q.values());return sorted(out)

def extract_piano(b,out):
 """Decode only the three original samples referenced by font19 program6."""
 ab=b.r.read(3);at=b.r.read(5);e=0x132a40+FONT*16;off,n=u('>2I',b.code,e);blob=ab[off:off+n];bank=b.code[e+10];ptr=u('>I',blob,8+PROGRAM*4)[0];_,lo,hi,decay=u('>4B',blob,ptr);regions=[];samples=[];seen={}
 for a,z,pos in[(0,lo+20,ptr+8),(lo+21,hi+21,ptr+16),(hi+22,127,ptr+24)]:
  sp,tuning=u('>If',blob,pos)
  if not sp or a>z:continue
  bits,addr,lp,bp=u('>4I',blob,sp);codec=bits>>28;size=bits&0xffffff;assert codec in(0,3);key=(addr,size)
  if key not in seen:
   ls,le,lc,lt=u('>4I',blob,lp);order,predictors=u('>2I',blob,bp);assert order in(1,2);book=np.array(u('>'+str(order*predictors*8)+'h',blob,bp+8)).reshape(predictors,order,8).tolist();saddr,ssize=u('>2I',b.code,0x133700+bank*16)
   if not ssize:saddr,ssize=u('>2I',b.code,0x133700+saddr*16)
   raw=at[saddr+addr:saddr+addr+size];fs=9 if codec==0 else 5;state=[0]*16;pcm=[]
   for off2 in range(0,len(raw),fs):
    frame=raw[off2:off2+fs].ljust(fs,b'\0');scale=1<<(frame[0]>>4);pred=frame[0]&15;assert pred<predictors;nib=[]
    for value in frame[1:]:
     vals=[value>>4,value&15]if codec==0 else[(value>>sh)&3 for sh in(6,4,2,0)]
     nib.extend((x-(16 if codec==0 else 4)if x>=(8 if codec==0 else 2)else x)*scale for x in vals)
    for half in(0,1):
     history=state[16-order:]if half==0 else state[8-order:8];vals=nib[half*8:half*8+8]
     for j in range(8):state[half*8+j]=((vals[j]<<11)+sum(book[pred][k][j]*history[k]for k in range(order))+sum(book[pred][order-1][j-k-1]*vals[k]for k in range(j)))>>11
    pcm.extend(max(-32768,min(32767,v))for v in state)
   assert len(pcm)>=le;seen[key]=len(samples);samples.append({'pcm':np.array(pcm[:le],dtype=np.int16),'loop_start':ls,'loop_end':le,'looped':bool(lc),'sampleBank':bank,'sampleAddress':addr,'nativeBytes':size,'codec':codec})
  regions.append({'range':[a,z],'sample':seen[key],'tuning':tuning})
 # Audition bank. Native game font and its envelope are never modified.
 data=[];shdr=[]
 for j,s in enumerate(samples):
  start=len(data);data.extend(s['pcm'].tolist());end=len(data);data.extend([0]*46);shdr.append(pack('<20sIIIIIBbHH',name(f'MM piano {j}'),start,end,start+s['loop_start'],start+s['loop_end'],32000,60,0,0,1))
 shdr.append(pack('<20sIIIIIBbHH',name('EOS'),len(data),len(data),len(data),len(data),32000,0,0,0,1));bags=[];gens=[]
 for r in regions:
  bags.append(pack('<HH',len(gens),0));cents=1200*math.log2(r['tuning']);coarse=round(cents/100);fine=round(cents-100*coarse);a,z=r['range'];s=samples[r['sample']]
  gens.extend([gen(43,a|(z<<8)),gen(58,60),gen(51,coarse),gen(52,fine),gen(54,1 if s['looped']else 0),gen(34,-12000),gen(36,-12000),gen(37,0),gen(38,round(1200*math.log2(.22))),gen(53,r['sample'])])
 bags.append(pack('<HH',len(gens),0));gens.append(gen(0,0))
 phdr=pack('<20sHHHIII',name('MM19:6 Original Piano'),PROGRAM,0,0,0,0,0)+pack('<20sHHHIII',name('EOP'),0,0,1,0,0,0);pbag=pack('<4H',0,0,1,0);pgen=gen(41,0)+gen(0,0);inst=pack('<20sH',name('Native piano'),0)+pack('<20sH',name('EOI'),len(regions))
 info=listchunk(b'INFO',chunk(b'ifil',pack('<HH',2,1))+chunk(b'isng',b'EMU8000\0')+chunk(b'INAM',b'MM original piano\0'));sdta=listchunk(b'sdta',chunk(b'smpl',pack('<'+str(len(data))+'h',*data)));pdta=listchunk(b'pdta',b''.join(chunk(tag,payload)for tag,payload in[(b'phdr',phdr),(b'pbag',pbag),(b'pmod',bytes(10)),(b'pgen',pgen),(b'inst',inst),(b'ibag',b''.join(bags)),(b'imod',bytes(10)),(b'igen',b''.join(gens)),(b'shdr',b''.join(shdr))]));(out/'MM-Original-Piano.sf2').write_bytes(chunk(b'RIFF',b'sfbk'+info+sdta+pdta))
 return {'font':FONT,'program':PROGRAM,'regions':regions,'decayIndex':decay,'samples':[{k:v for k,v in s.items()if k!='pcm'}for s in samples],'pcmSHA256':[hashlib.sha256(s['pcm'].tobytes()).hexdigest()for s in samples],'nativeFontUnchanged':True}

def compose(source,out):
 m=mido.MidiFile(source);original=pairs(m.tracks[13],m.ticks_per_beat);notes=[]
 def add(a,z,k,v,ch,role):
  a=round(a*48);z=round(z*48)
  if z>a and 21<=k<=108:notes.append({'start':a,'end':min(END,z),'pitch':k,'velocity':max(1,min(127,round(v))),'channel':ch,'hand':CHANNELS[ch][1],'role':role})
 # Original complete melody after its six-beat introduction. Preserve pitches
 # and attacks; the piano's phrase gate is made more legato and emphatic.
 for a,z,k,v in original:
  if not 6<=a<102:continue
  x=a-6;length=min(max(z-a,.60),3.7);add(x,x+length,k,max(96,min(123,v+15)),0,'original melody')
  if 12<=x<90 and k>=62:add(x,x+min(length,.87),k+12,88+min(18,(x//12)*2),1,'octave melody')
 # The authentic bass sequence supplies the harmony throughout the source.
 harmony=[(0,9,41,[5,9,0,4]),(9,12,40,[4,7,11,2]),(12,21,41,[5,9,0,4]),(21,24,40,[4,7,11,2]),(24,30,38,[2,5,9,0]),(30,36,36,[0,4,7,11]),(36,42,38,[2,5,9,0]),(42,48,36,[0,4,7,11]),(48,54,46,[10,2,5,9]),(54,60,45,[9,0,4,7]),(60,66,43,[7,10,2,5]),(66,72,41,[5,9,0,4]),(72,78,46,[10,2,5,9]),(78,84,45,[9,0,4,7]),(84,90,46,[10,2,5,9]),(90,93,47,[11,2,5,9]),(93,96,40,[4,8,11,2]),(96,105,41,[5,9,0,4]),(105,108,40,[4,7,11,2]),(108,117,41,[5,9,0,4])]
 for a,z,root,pcs in harmony:
  for beat in range(int(a),int(z),3):
   accent=111 if beat>=48 else 100
   for kk in(root,root+12):add(beat,beat+.79,kk,accent,3,'left octave bass')
   if beat>=24:
    for kk in(root,root+12):add(beat+1.5,beat+2.10,kk,accent-12,3,'left octave answer')
  # Left-hand rolling accompaniment: eighths at first, then sixteenths.
  step=.5 if a<12 else .25;pool=sorted(k for k in range(max(36,root),65)if k%12 in pcs);pattern=list(range(min(7,len(pool))))+list(range(min(7,len(pool))-2,0,-1));t=a;j=0
  while t<z-1e-6:
   k=pool[pattern[j%len(pattern)]];vel=69+int(a/120*18)+(9 if j%4==0 else 0)+round(4*math.sin(j*.7));add(t,t+step*.84,k,vel,4,'left arpeggio');t+=step;j+=1
  # Treble figures weave around the original tune, with a bright octave reprise.
  if a>=6:
   step=.5 if a<12 else .25 if a<96 else .125;low=72 if a<48 else 77;pool=sorted(k for k in range(low,97)if k%12 in pcs);pat=list(range(len(pool)))+list(range(len(pool)-2,0,-1));t=a;j=0
   while t<z-1e-6:
    k=pool[pat[j%len(pat)]];vel=(66 if a<48 else 74 if a<96 else 84)+(7 if j%4==0 else 0)+round(3*math.sin(j*.9));add(t,t+step*.76,k,vel,2,'treble filigree');t+=step;j+=1
 # The cadenza replays the recognizable B-A-F / B-A-E-D-E motif, now in octaves.
 for a,z,k,v in original:
  x=a-6
  if 0<=x<18:
   add(96+x,96+x+min(max(z-a,.65),.9),k+12,119,0,'cadenza original motif')
   add(96+x,96+x+min(max(z-a,.65),.9),k,99,1,'cadenza octave motif')
 for a,k in[(114,83),(114.5,81),(115,77),(115.5,76),(116,74),(116.5,76)]:add(a,a+.40,k,117,0,'closing original motif')
 # A deliberately excessive two-hand, rolled Fmaj9 cadence, then let it ring.
 for j,k in enumerate([41,48,53,57]):add(117+j/24,119.7,k,119-j*3,3,'final bass chord')
 for j,k in enumerate([72,76,81,84]):add(117+.125+j/24,119.7,k,116+j*2,0,'final treble chord')
 add(117+.3,119.7,89,125,5,'final high F')
 # Equal-key overlap is ambiguous in MIDI and cannot be shown twice clearly.
 # Preserve every attack, shortening only its predecessor's gate when needed.
 grouped=defaultdict(list)
 for n in notes:grouped[(n['channel'],n['pitch'])].append(n)
 for group in grouped.values():
  group.sort(key=lambda n:n['start'])
  for n,nxt in zip(group,group[1:]):n['end']=min(n['end'],nxt['start'])
 notes=[n for n in notes if n['end']>n['start']];notes.sort(key=lambda n:(n['start'],n['hand'],n['pitch'],n['channel']));assert min(n['pitch']for n in notes)>=21
 return notes,len([n for n in notes if n['role']=='original melody'])

def midi_and_sequence(notes,out,seq64):
 m=mido.MidiFile(ticks_per_beat=PPQ);meta=mido.MidiTrack();m.tracks.append(meta);meta.extend([mido.MetaMessage('track_name',name='Song of Healing - piano encore'),mido.MetaMessage('set_tempo',tempo=round(60000000/BPM)),mido.MetaMessage('time_signature',numerator=3,denominator=4),mido.MetaMessage('end_of_track',time=BEATS*PPQ)])
 text=['; Finite native MM19:6 piano encore. All notes are present in score.bin.','_start:','    mutebhv 32','    mutescale 50','    initchan 0x003f']
 text +=[f'    startchan {ch}, ch{ch}'for ch in CHANNELS];text +=['    svol 83',f'    tempo {BPM}',f'    delay {END}','    disablechan 0x003f','    end'];layer_counts={};native_rows=[]
 for ch,(title,hand,volume,pan,priority)in CHANNELS.items():
  tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage('track_name',name=title));tr.extend([mido.Message('program_change',channel=ch,program=PROGRAM),mido.Message('control_change',channel=ch,control=7,value=volume),mido.Message('control_change',channel=ch,control=10,value=pan),mido.Message('control_change',channel=ch,control=91,value=20)])
  ev=[];channel=[n for n in notes if n['channel']==ch];layers=[]
  for n in sorted(channel,key=lambda n:(n['start'],n['end'],n['pitch'])):
   layer=next((x for x in layers if x[-1]['end']<=n['start']),None)
   if layer is None:layer=[];layers.append(layer)
   layer.append(n);ev +=[(n['start'],1,n),(n['end'],0,n)]
  assert len(layers)<=4,(ch,len(layers));layer_counts[ch]=len(layers);last=0
  for tick,on,n in sorted(ev,key=lambda x:(x[0],x[1],x[2]['pitch'])):
   at=tick*4;tr.append(mido.Message('note_on'if on else'note_off',channel=ch,note=n['pitch'],velocity=n['velocity']if on else 0,time=at-last));last=at
  tr.append(mido.MetaMessage('end_of_track',time=BEATS*PPQ-last));text +=[f'ch{ch}:','    shortoff',f'    instr {PROGRAM}',f'    cvol {volume}',f'    cpan {pan}','    reverb 20',f'    notepriority {priority}']+[f'    startlayer {j}, ch{ch}_l{j}'for j in range(len(layers))]+[f'    delay {END}','    end']
  for j,layer in enumerate(layers):
   shift=max(0,((max(n['pitch']for n in layer)-84+11)//12)*12);assert min(n['pitch']for n in layer)>=21+shift;
   text +=[f'ch{ch}_l{j}:',f'    ltp {shift}'];last=0
   for n in layer:
    if n['start']>last:text.append(f"    ldelay {n['start']-last}")
    text.append(f"    notedvg {n['pitch']-21-shift}, {n['end']-n['start']}, {n['velocity']}, 0");last=n['end'];native_rows.append((n['start'],n['end'],ch,n['pitch'],n['velocity']))
   if last<END:text.append(f'    ldelay {END-last}')
   text.append('    end')
 p=out/'Song-of-Healing-Klavier-Eskalation';m.save(p.with_suffix('.mid'));p.with_suffix('.mus').write_text('\n'.join(text)+'\n');subprocess.run([seq64,'--in='+str(p.with_suffix('.mus')),'--out='+str(p.with_suffix('.aseq')),'--abi=zelda','--dialect=communitymusic'],check=True,stdout=(out/'assemble.log').open('w'));subprocess.run([seq64,'--in='+str(p.with_suffix('.aseq')),'--out='+str(out/'native-roundtrip.mid'),'--abi=zelda'],check=True,stdout=(out/'roundtrip.log').open('w'))
 rt=mido.MidiFile(out/'native-roundtrip.mid');actual=[]
 for ch,tr in enumerate(rt.tracks[1:]):
  for a,z,k,v in pairs(tr,rt.ticks_per_beat):actual.append((round(a*48),round(z*48),ch,k,v))
 expected=sorted(native_rows);assert sorted(actual)==expected,(len(actual),len(expected),next(((a,e)for a,e in zip(sorted(actual),expected)if a!=e),None));return layer_counts

def render(notes,out):
 rate=44100;lib=C.CDLL('libfluidsynth.so.3')
 def bind(n,ret,*args):f=getattr(lib,n);f.restype=ret;f.argtypes=list(args);return f
 P,I,S=C.c_void_p,C.c_int,C.c_char_p;settings=bind('new_fluid_settings',P)();sn=bind('fluid_settings_setnum',I,P,S,C.c_double);si=bind('fluid_settings_setint',I,P,S,I);sn(settings,b'synth.sample-rate',rate);sn(settings,b'synth.gain',.23);si(settings,b'synth.reverb.active',1);si(settings,b'synth.chorus.active',0);si(settings,b'synth.polyphony',128)
 synth=bind('new_fluid_synth',P,P)(settings);fid=bind('fluid_synth_sfload',I,P,S,I)(synth,str(out/'MM-Original-Piano.sf2').encode(),0);assert fid>=0;sel=bind('fluid_synth_program_select',I,P,I,I,I,I);cc=bind('fluid_synth_cc',I,P,I,I,I);on=bind('fluid_synth_noteon',I,P,I,I,I);off=bind('fluid_synth_noteoff',I,P,I,I);write=bind('fluid_synth_write_float',I,P,I,P,I,I,P,I,I)
 for ch,(_,hand,volume,pan,pri)in CHANNELS.items():assert sel(synth,ch,fid,0,PROGRAM)==0;cc(synth,ch,7,volume);cc(synth,ch,10,pan)
 events=[]
 for n in notes:events.extend([(n['start'],1,n),(n['end'],0,n)])
 audio=np.zeros((round((BEATS*60/BPM+1.2)*rate),2),np.float32);cursor=0
 def advance(stop):
  nonlocal cursor
  while cursor<stop:
   count=min(2048,stop-cursor);a=np.empty(count,np.float32);z=np.empty(count,np.float32);assert write(synth,count,a.ctypes.data,0,1,z.ctypes.data,0,1)==0;audio[cursor:cursor+count,0]=a;audio[cursor:cursor+count,1]=z;cursor+=count
 for tick,attack,n in sorted(events,key=lambda e:(e[0],e[1])):
  advance(round(tick/48*60/BPM*rate));(on if attack else off)(synth,n['channel'],n['pitch'],n['velocity'])if attack else off(synth,n['channel'],n['pitch'])
 advance(len(audio));bind('delete_fluid_synth',None,P)(synth);bind('delete_fluid_settings',None,P)(settings);peak=float(abs(audio).max());assert peak>0 and np.isfinite(audio).all();audio*=.85/peak
 with wave.open(str(out/'Song-of-Healing-Klavier-Eskalation.wav'),'wb')as w:w.setparams((2,2,rate,len(audio),'NONE',''));w.writeframes(np.round(audio*32767).astype('<i2').tobytes())
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'Song-of-Healing-Klavier-Eskalation.wav'),'-c:a','libmp3lame','-b:a','192k',str(out/'Song-of-Healing-Klavier-Eskalation.mp3')],check=True)


def build(source,out,seq64,with_render=True):
 out.mkdir(exist_ok=True,parents=True);b=Builder(source.read_bytes());off,n=u('>2I',b.code,0x132ef0+11*16);orig=b.r.read(4)[off:off+n];(out/'Song-of-Healing-Original.aseq').write_bytes(orig);subprocess.run([seq64,'--in='+str(out/'Song-of-Healing-Original.aseq'),'--out='+str(out/'Song-of-Healing-Original.mid'),'--abi=zelda'],check=True,stdout=(out/'extract.log').open('w'));notes,preserved=compose(out/'Song-of-Healing-Original.mid',out);layers=midi_and_sequence(notes,out,seq64);piano=extract_piano(b,out)
 score=[{'start_ms':round(n['start']/48*60000/BPM),'duration_ms':round((n['end']-n['start'])/48*60000/BPM),'pitch':n['pitch'],'hand':n['hand']}for n in notes];(out/'score.bin').write_bytes(b''.join(pack('>IHBB',e['start_ms'],e['duration_ms'],e['pitch'],e['hand'])for e in score));payload={'bpm':BPM,'beats':BEATS,'ticksPerQuarter':48,'nativeEndTicks':END,'duration_ms':round(BEATS*60000/BPM),'duration_seconds':BEATS*60/BPM,'hands':{'0':'right / treble','1':'left / bass'},'events':score};(out/'score.json').write_text(json.dumps(payload,indent=2));(out/'notes.json').write_text(json.dumps(notes,indent=2));points=sorted([(n['start'],1)for n in notes]+[(n['end'],-1)for n in notes]);active=peak=0
 for tick,delta in points:active+=delta;peak=max(peak,active)
 assert active==0 and peak<=14
 manifest={'nativeFont':FONT,'nativeProgram':PROGRAM,'fontListBytes':[1,FONT],'nativeSequenceBytes':len((out/'Song-of-Healing-Klavier-Eskalation.aseq').read_bytes()),'sequenceTicks':END,'sequencePPQ':48,'tempoBPM':BPM,'durationSeconds':BEATS*60/BPM,'noteAttacks':len(notes),'originalMelodyAttacksRetained':preserved,'fullNativeMidiRoundTripPassed':True,'looping':False,'maxSimultaneousHeldNotes':peak,'layersPerChannel':layers,'originalSequenceSHA256':hashlib.sha256(orig).hexdigest(),'piano':piano,'auditionExternalRenderer':True,'originalMMSamplesOnly':True};(out/'music.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(manifest,indent=2))
 if with_render:render(notes,out)
 return manifest
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_rom',type=Path);p.add_argument('output',type=Path);p.add_argument('--seq64',default='/tmp/layton/seq64/seq64_console');p.add_argument('--no-render',action='store_true');a=p.parse_args();build(a.source_rom,a.output,a.seq64,not a.no_render)
