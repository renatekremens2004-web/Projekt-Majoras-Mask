/* Read-only native piano attack/allocation telemetry. Include after r8/r16/r32.
 * Call native_audit_frame(frame) once after each retro_run. No emulated writes.
 * P rows: actual unmuted NOTE script observed. A rows: voice allocation verified.
 */
typedef struct { unsigned parsed,allocated; } NativePianoAuditSlot;
static NativePianoAuditSlot native_piano_slots[6][4];
static FILE *native_piano_log;
static int native_piano_note_cmd(unsigned pc,unsigned last,unsigned *raw,unsigned *dur) {
 if(!n64_pointer(pc)||pc<0x80000005u)return 0;
 if(r8(pc-1)!=0||r8(pc-2)>127)return 0;
 if(r8(pc-4)<64&&r8(pc-3)<128){*raw=r8(pc-4);*dur=r8(pc-3);if(*dur==last&&*dur)return 1;}
 if(r8(pc-5)<64&&(r8(pc-4)&128)){*raw=r8(pc-5);*dur=((r8(pc-4)&127)<<8)|r8(pc-3);if(*dur==last&&*dur)return 1;}
 return 0;
}
static void native_audit_frame(unsigned host) {
 unsigned sp=0x801fc910u;
 if(r8(sp+4)!=99||!(r8(sp)&128))return;
 unsigned delay=r16(sp+0x10);if(!delay||delay>5760)return;
 if(!native_piano_log){native_piano_log=fopen("piano-native-layers.csv","w");if(!native_piano_log)return;setvbuf(native_piano_log,0,_IOLBF,0);fprintf(native_piano_log,"type,host,seq_tick,channel,layer,script_pc,midi,decoded_midi,duration,remaining,note,parent,parent_match,sample_enabled,recovered_start_tick\n");}
 for(unsigned ch=0;ch<6;ch++){
  unsigned c=r32(sp+0x38+ch*4);if(!n64_pointer(c))continue;
  for(unsigned j=0;j<4;j++){
   unsigned l=r32(c+0x54+j*4);if(!n64_pointer(l))continue;
   unsigned flags=r8(l);if(!(flags&128)||(flags&32))continue;
   unsigned pc=r32(l+0x64),duration=r16(l+0x26),raw=0,parsedDuration=0;
   if(!native_piano_note_cmd(pc,duration,&raw,&parsedDuration))continue;
   unsigned key=r8(l+4)+21,note=r32(l+0x3c),parent=n64_pointer(note)?r32(note+0x48):0;
   unsigned matched=parent==l,enabled=n64_pointer(note)?!!(r8(note+0xd8)&128):0;
   int decoded=(int)raw+(int16_t)r16(l+0x22)+(int16_t)r16(c+0x28)+(int16_t)r16(sp+0x0e)+21;
   unsigned tick=5760-delay,remaining=r16(l+0x1a);int onset=(int)tick-(int)duration+(int)remaining;
   NativePianoAuditSlot *a=&native_piano_slots[ch][j];
   if(a->parsed!=pc){a->parsed=pc;fprintf(native_piano_log,"P,%u,%u,%u,%u,%08x,%u,%d,%u,%u,%08x,%08x,%u,%u,%d\n",host,tick,ch,j,pc,key,decoded,duration,remaining,note,parent,matched,enabled,onset);}
   if(a->allocated!=pc&&matched){a->allocated=pc;fprintf(native_piano_log,"A,%u,%u,%u,%u,%08x,%u,%d,%u,%u,%08x,%08x,%u,%u,%d\n",host,tick,ch,j,pc,key,decoded,duration,remaining,note,parent,matched,enabled,onset);}
  }
 }
}
