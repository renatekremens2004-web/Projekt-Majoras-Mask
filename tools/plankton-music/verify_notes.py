"""Independently execute the original raw SSEQ, compare every MIDI note.
This reader does not use ndspy's event parser or its event sizes.
"""
import collections,json,struct,sys
from pathlib import Path
import mido
source,midi=map(Path,sys.argv[1:]);raw=source.read_bytes();data=raw[struct.unpack_from('<I',raw,24)[0]:];starts={0:0};p=3
while data[p]==0x93:starts[data[p+1]]=int.from_bytes(data[p+2:p+5],'little');p+=5
expected=[];loops={}
for voice,start in starts.items():
 p=start;t=0;wait=True;transpose=0;stack=[];times={}
 def vlq():
  global p
  value=0
  while True:
   v=data[p];p+=1;value=(value<<7)|(v&127)
   if v<128:return value
 for i in range(100000):
  times.setdefault(p,t);op=data[p];p+=1
  if op<128:
   velocity=data[p]&127;p+=1;duration=vlq();expected.append((voice,t,op+transpose,velocity));expected.append((voice,t+max(1,duration),op+transpose,-1))
   if wait:t+=duration
  elif op==0x80:t+=vlq()
  elif op==0x81:vlq()
  elif op==0x93:p+=4
  elif op in [0x94,0x95]:
   target=int.from_bytes(data[p:p+3],'little');p+=3
   if op==0x94:loops[voice]=[times[target],t];break
   stack.append(p);p=target
  elif op==0xfd:p=stack.pop()
  elif op==0xff:break
  elif op==0xfe:p+=2
  elif 0xc0<=op<=0xd6:
   v=data[p];p+=1
   if op==0xc7:wait=bool(v)
   elif op==0xc3:transpose=v if v<128 else v-256
  elif op in [0xe0,0xe1,0xe3]:p+=2
  else:raise ValueError((voice,hex(p-1),hex(op)))
 else:raise ValueError('Unterminated raw track')
 assert not stack
actual=[]
for track in mido.MidiFile(midi).tracks:
 tick=0
 for event in track:
  tick+=event.time
  if event.type=='note_on':actual.append((event.channel,tick,event.note,event.velocity if event.velocity else -1))
  elif event.type=='note_off':actual.append((event.channel,tick,event.note,-1))
assert collections.Counter(expected)==collections.Counter(actual)
print(json.dumps({'raw_source_notes_match_midi':True,'note_on_and_off_events_compared':len(expected),'source_loop_ticks_by_voice':loops}))
