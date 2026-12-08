"""Render exported MIDI with its extracted sample bank via libfluidsynth.
This is an external audition, not an emulator recording.
"""
import ctypes as C,json,sys,wave
from pathlib import Path
import mido,numpy as np
midi,soundfont,output=map(Path,sys.argv[1:]);rate=44100
lib=C.CDLL('libfluidsynth.so.3')
def bind(n,ret,*args):
 f=getattr(lib,n);f.restype=ret;f.argtypes=list(args);return f
ptr=C.c_void_p;I=C.c_int;S=C.c_char_p
settings=bind('new_fluid_settings',ptr)();bind('fluid_settings_setnum',I,ptr,S,C.c_double)(settings,b'synth.sample-rate',rate);lib.fluid_settings_setnum(settings,b'synth.gain',.20)
setint=bind('fluid_settings_setint',I,ptr,S,I);setint(settings,b'synth.reverb.active',0);setint(settings,b'synth.chorus.active',0)
synth=bind('new_fluid_synth',ptr,ptr)(settings);assert synth
assert bind('fluid_synth_sfload',I,ptr,S,I)(synth,str(soundfont).encode(),1)>=0
noteon=bind('fluid_synth_noteon',I,ptr,I,I,I);noteoff=bind('fluid_synth_noteoff',I,ptr,I,I);cc=bind('fluid_synth_cc',I,ptr,I,I,I);program=bind('fluid_synth_program_change',I,ptr,I,I);bend=bind('fluid_synth_pitch_bend',I,ptr,I,I)
write=bind('fluid_synth_write_float',I,ptr,I,ptr,I,I,ptr,I,I);blocks=[]
def advance(frames):
 while frames:
  n=min(frames,4096);left=np.empty(n,np.float32);right=np.empty(n,np.float32);assert write(synth,n,left.ctypes.data,0,1,right.ctypes.data,0,1)==0;blocks.append(np.column_stack([left,right]));frames-=n
seconds=0;cursor=0
for event in mido.MidiFile(midi):
 seconds+=event.time;target=round(seconds*rate);advance(target-cursor);cursor=target
 if event.type=='note_on':noteon(synth,event.channel,event.note,event.velocity)
 elif event.type=='note_off':noteoff(synth,event.channel,event.note)
 elif event.type=='control_change':cc(synth,event.channel,event.control,event.value)
 elif event.type=='program_change':program(synth,event.channel,event.program)
 elif event.type=='pitchwheel':bend(synth,event.channel,event.pitch+8192)
for ch in range(16):cc(synth,ch,123,0)
advance(rate*2);signal=np.concatenate(blocks);assert np.isfinite(signal).all();peak=float(np.max(np.abs(signal)));assert peak>0
# Audition volume only; the exported MIDI dynamics are left intact.
signal*=.92/peak;pcm=np.round(signal*32767).astype('<i2')
with wave.open(str(output),'wb')as w:w.setparams((2,2,rate,len(pcm),'NONE','not compressed'));w.writeframes(pcm.tobytes())
report={'external_soundfont_audition':True,'emulator_recording':False,'sample_rate':rate,'duration_seconds':len(pcm)/rate,'original_peak':peak,'normalized_peak':float(np.max(np.abs(signal))),'rms':float(np.sqrt(np.mean(signal**2)))};output.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
bind('delete_fluid_synth',None,ptr)(synth);bind('delete_fluid_settings',None,ptr)(settings)
