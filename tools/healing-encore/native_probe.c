#include <signal.h>
#include <execinfo.h>
#include <unistd.h>
#include "libretro.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
#include <math.h>
static uint8_t *ram;
static unsigned noRecordMode;
static unsigned frame, buttons, fmt;
static unsigned settledAt, routePoint;
static void save_state(const char *name){size_t n=retro_serialize_size();void *b=malloc(n);if(retro_serialize(b,n)){FILE*f=fopen(name,"wb");fwrite(b,1,n,f);fclose(f);}free(b);}
static int stick_x, stick_y, right_x, right_y;
static FILE *video, *audio;
static unsigned retryPrompt;
static int capture;
static size_t video_frames, audio_frames;
static const struct retro_core_option_v2_definition* defaults;
static unsigned char pixels[960*720*3];
#include "../farmers-lottery/native_hardware_720.h"
static uint32_t r32(unsigned a){uint32_t x;memcpy(&x,ram+(a&0x7fffff),4);return x;}
static unsigned r8(unsigned a){return ram[(a&0x7fffff)^3];}
static unsigned r16(unsigned a){return r8(a)*256+r8(a+1);}
static float rf(unsigned a){uint32_t x=r32(a);float y;memcpy(&y,&x,4);return y;}
static void w32(unsigned a,unsigned x){memcpy(ram+(a&0x7fffff),&x,4);}
static void w8(unsigned a,unsigned x){ram[(a&0x7fffff)^3]=x;}
static void w16(unsigned a,unsigned x){w8(a,x>>8);w8(a+1,x);}
static void wf(unsigned a,float x){uint32_t raw;memcpy(&raw,&x,4);w32(a,raw);}
static void logmsg(enum retro_log_level l,const char *fmt,...){if(l==RETRO_LOG_DEBUG)return;va_list v;va_start(v,fmt);vfprintf(stderr,fmt,v);va_end(v);}
static bool env(unsigned cmd,void *data){
 static const char *path=".";
 switch(cmd){
 case RETRO_ENVIRONMENT_GET_CORE_OPTIONS_VERSION: *(unsigned*)data=2;return true;
 case RETRO_ENVIRONMENT_SET_CORE_OPTIONS_V2: defaults=((struct retro_core_options_v2*)data)->definitions;return true;
 case RETRO_ENVIRONMENT_SET_CORE_OPTIONS_V2_INTL:defaults=((struct retro_core_options_v2_intl*)data)->us->definitions;return true;
 case RETRO_ENVIRONMENT_SET_HW_RENDER:{
 struct retro_hw_render_callback* h=data;
 h->get_current_framebuffer=framebuffer;h->get_proc_address=glproc;
 hardware=*h;fprintf(stderr,"Hardware request context %u version %u.%u bottom=%d\n",h->context_type,h->version_major,h->version_minor,h->bottom_left_origin);return true;}
 case RETRO_ENVIRONMENT_GET_PREFERRED_HW_RENDER:*(unsigned*)data=RETRO_HW_CONTEXT_OPENGL_CORE;return true;
 case RETRO_ENVIRONMENT_GET_LOG_INTERFACE: ((struct retro_log_callback*)data)->log=logmsg;return true;
 case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY: case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:*(const char**)data=path;return true;
 case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:fmt=*(enum retro_pixel_format*)data;return true;
 case RETRO_ENVIRONMENT_GET_INPUT_BITMASKS: return true;
 case RETRO_ENVIRONMENT_GET_CAN_DUPE: *(bool*)data=true;return true;
 case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:*(bool*)data=false;return true;
 case RETRO_ENVIRONMENT_GET_VARIABLE:{
 struct retro_variable *v=data;v->value=NULL;if(defaults)for(const struct retro_core_option_v2_definition* d=defaults;d->key;d++)if(!strcmp(d->key,v->key)){v->value=d->default_value;break;}
 if(strstr(v->key,"-rdp-plugin"))v->value="gliden64";
 if(strstr(v->key,"-astick-sensitivity"))v->value="100";
 if(strstr(v->key,"-astick-deadzone"))v->value="15";
 if(strstr(v->key,"-rsp-plugin"))v->value="hle";
 if(strstr(v->key,"-cpucore"))v->value="dynamic_recompiler";
 if(strstr(v->key,"-angrylion-multithread"))v->value="1";
 if(strstr(v->key,"-43screensize"))v->value=noRecordMode?"320x240":"960x720";
 if(strstr(v->key,"-EnableNativeResFactor"))v->value="0";
 if(strstr(v->key,"-ThreadedRenderer"))v->value="False";
 if(strstr(v->key,"-aspect"))v->value="4:3";
 if(strstr(v->key,"-BilinearMode"))v->value="standard";
 if(strstr(v->key,"-FrameDuping"))v->value="True";
 return v->value!=NULL;}
 default:return false;
 }}
static void vid(const void *src,unsigned w,unsigned h,size_t pitch){
 if(!src||!w||!h||!capture)return;
 if(src==RETRO_HW_FRAME_BUFFER_VALID){
   glBindFramebuffer(0x8d40,0);glPixelStorei(0x0d05,1);glFinish();
   glReadPixels(0,0,960,720,0x1908,0x1401,rgba);
   for(unsigned y=0;y<720;y++)for(unsigned x=0;x<960;x++){
     unsigned a=((719-y)*960+x)*4,b=(y*960+x)*3;
     pixels[b]=rgba[a];pixels[b+1]=rgba[a+1];pixels[b+2]=rgba[a+2];
   }
   if(frame%100==0)fprintf(stderr,"VIDEO %u %u %u genuine hardware frame\n",frame,w,h);
 }
}
static size_t sound(const int16_t *d,size_t n){if(capture&&audio)audio_frames+=fwrite(d,4,n,audio);return n;}
static void samp(int16_t l,int16_t r){int16_t d[]={l,r};sound(d,1);}
static void poll(void){}
static int16_t input(unsigned p,unsigned dev,unsigned idx,unsigned id){if(p)return 0;if(dev==RETRO_DEVICE_ANALOG&&idx==RETRO_DEVICE_INDEX_ANALOG_RIGHT)return id==0?right_x:right_y;if(dev==RETRO_DEVICE_ANALOG&&idx==RETRO_DEVICE_INDEX_ANALOG_LEFT)return id==1?stick_y:stick_x;if(dev!=RETRO_DEVICE_JOYPAD)return 0;return id==RETRO_DEVICE_ID_JOYPAD_MASK?buttons:id<16&&((buttons>>id)&1);}
static unsigned play(void){
 static unsigned p;
 if(p&&r8(p+0x9b)==1&&r32(p+0x800)==(0x80000000u|(p+0x220))&&r32(p+0x1ccc)>>24==0x80)return p;
 for(p=0x200000;p<0x780000;p+=8)if(r8(p+0x9b)==1&&r32(p+0x800)==(0x80000000u|(p+0x220))&&r16(p+0xa4)<0x72&&r32(p+0x1ccc)>>24==0x80)return p;
 return p=0;
}
static void toward(unsigned p, unsigned player, float x, float z, float speed) {
 unsigned camera=r32(p+0x800+4*r16(p+0x810));
 float dx=x-rf(player+0x24), dz=z-rf(player+0x2c);
 if(dx*dx+dz*dz<64.f)return;
 float theta=atan2f(dx,dz)-(int16_t)r16(camera+0x136)*(float)(M_PI/32768.);
 stick_x=(int)(-sinf(theta)*speed);
 stick_y=(int)(-cosf(theta)*speed);
}
static int n64_pointer(unsigned a){return a>=0x80000000u && a<0x80800000u;}
static unsigned memory_stats(unsigned p){
 unsigned found=0;
 for(unsigned a=0x1b0000;a<0x220000;a+=4){
  unsigned head=r32(a),n=head,total=0,max=0,count=0,previous=0;
  if(!n64_pointer(head)||head<0x801f0000||r16(head)!=0x7373||r8(a+0x21)!=1)continue;
  for(;n64_pointer(n)&&r16(n)==0x7373&&count<1000;previous=n,n=r32(n+8)){
   if(r32(n+12)!=previous||r16(n+2)>1)break;
   unsigned bytes=r32(n+4);
   if(bytes>0x800000)break;
   if(r16(n+2)){total+=bytes;if(bytes>max)max=bytes;}
   count++;
  }
  if(!n&&count>1){
   if(total>found)found=total;
   fprintf(stderr,"ARENA %06x nodes=%u free=%u largest=%u failures=%u ",a,count,total,max,r8(a+0x20));
  }
 }
 fprintf(stderr,"roomBuffer=%u objects=%u previousRoom=%d\n",
 r32(p+0x1870c)-r32(p+0x18708),r8(p+0x17d90),(int8_t)r8(p+0x186f4));
 return found;
}

static unsigned min_free=0xffffffffu,min_largest=0xffffffffu,max_room,failed_frames,samples;
static void sample_memory(unsigned p) {
 unsigned a=0x1ec980, node=r32(a), previous=0,count=0,free_bytes=0,largest=0;
 if(r8(a+0x21)!=1)return;
 while(n64_pointer(node)&&r16(node)==0x7373&&count<1000&&r32(node+12)==previous){
  unsigned bytes=r32(node+4);
  if(r16(node+2)){free_bytes+=bytes;if(bytes>largest)largest=bytes;}
  previous=node;node=r32(node+8);count++;
 }
 if(node!=0||count<2)return;
 samples++;if(r8(a+0x20))failed_frames++;
 if(free_bytes<min_free)min_free=free_bytes;
 if(largest<min_largest)min_largest=largest;
 unsigned start=r32(p+0x18708),end=r32(p+0x1870c);
 if(n64_pointer(start)&&n64_pointer(end)&&end>start&&end-start>max_room)max_room=end-start;
}
#include "native_audio_audit.h"
static void run_frame(void) {
 unsigned sound_index=r8(0x801d3da0);
 retro_run();
 native_audit_frame(frame);
 unsigned end=r8(0x801d3da0);
 for(;sound_index!=end;sound_index=(sound_index+1)&255) {
  unsigned e=0x801f6000+20*sound_index,id=r16(e);
  if(id==0x20ed||id==0x2036||id==0x2837||id==0x28e1||id==0x28a7||id==0x28d5) {
   unsigned gain=r32(e+0x10),pitch=r32(e+0x0c);
   if(n64_pointer(gain)&&n64_pointer(pitch))
    fprintf(stderr,"SFX f=%u id=%04x gain=%.3f pitch=%.3f\n",frame,id,rf(gain),rf(pitch));
  }
 }
 if(capture) {
  if(fwrite(pixels,1,sizeof pixels,video)!=sizeof pixels) exit(9);
  video_frames++;
 }
}
static void crash(int sig){void* calls[32];int n=backtrace(calls,32);backtrace_symbols_fd(calls,n,2);_exit(128+sig);}

static void photograph(unsigned t){char name[80];snprintf(name,sizeof name,"frame-%u.ppm",t);FILE*f=fopen(name,"wb");fprintf(f,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,f);fclose(f);}
int main(int argc,char **argv){
 signal(SIGSEGV,crash);if(argc!=5&&argc!=6)return 64;unsigned variant=atoi(argv[2]),record=atoi(argv[3]),total=atoi(argv[4]);unsigned stressAt=0;if(variant==3&&record)return 69;
 noRecordMode=!record;retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();start_graphics();
 FILE*f=fopen(argv[1],"rb");if(!f)return 2;fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);void*data=malloc(n);if(fread(data,1,n,f)!=n)return 3;fclose(f);struct retro_game_info game={.path=argv[1],.data=data,.size=n};if(!retro_load_game(&game))return 4;struct retro_system_av_info av;retro_get_system_av_info(&av);fprintf(stderr,"CORE AV fps=%.12f sample_rate=%.12f geometry=%ux%u max=%ux%u\n",av.timing.fps,av.timing.sample_rate,av.geometry.base_width,av.geometry.base_height,av.geometry.max_width,av.geometry.max_height);if(hardware.context_reset)hardware.context_reset();retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);if(!ram||retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)!=8388608)return 5;
 unsigned stateOffset=0;const char*stateEnv=getenv("HEALING_STATE_OFFSET");if(stateEnv)stateOffset=strtoul(stateEnv,0,0);
 unsigned shortenDelay=getenv("HEALING_CONTINUATION_FIXTURE")!=NULL,shortenedAt=0;if(shortenDelay&&record)return 68;
 unsigned restored=0;if(argc==6){FILE*st=fopen(argv[5],"rb");if(!st)return 6;fseek(st,0,SEEK_END);size_t sn=ftell(st);rewind(st);void*sd=malloc(sn);fread(sd,1,sn,st);fclose(st);if(!retro_unserialize(sd,sn))return 7;free(sd);ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);restored=1;}
 unsigned save=0x1e6ef0,stage=restored?1:0,at=0,demo=0,prompt=0,learned=0,human=0,dekuMask=0,cInputs=0,lastText=~0u,lastMode=~0u,lastAction=~0u,lastCue=~0u,lastCam=~0u,lastOca=~0u;unsigned returnAt=0,idleCandidate=0;float returnX=0,returnZ=0,returnDistance=0;
 unsigned phaseMask=0,phaseOneAt=0,phaseTwoAt=0,phaseFourAt=0,maxElapsed=0,maxDraw=0,maxCommands=0,maxActive=0,maxScoreErrors=0,maxStripped=0,seqEverStarted=0,resumeSeen=0,lastPhase=~0u,maxNativeDelay=0,maxHeads=0,originalSeqRow[4]={0};FILE*enc=fopen("encore.csv","w");fprintf(enc,"host,game,phase,elapsed,owner,active,draws,max_commands,score_errors,stripped,started,resume,seq_enabled,seq_id,seq_delay,seq_counter,cache0,cache1,load_status,last_heads,max_heads\n");
 FILE*trace=fopen("trace.csv","w");fprintf(trace,"host,game,scene,room,csframe,csstate,cam,msg,mode,oca_mode,oca_action,anim,cue,form,quest,staff_button,staff_state,staff_pos,eye_x,eye_y,eye_z,at_x,at_y,at_z,fov\n");
 for(frame=0;frame<total;frame++){
  unsigned p=frame>120?play():0,pl=p?r32(p+0x1ccc):0;buttons=0;stick_x=stick_y=right_x=right_y=0;
  if(p&&stage==0&&frame>330){
   w8(save+0x20,3);w8(save+0x21,0);w8(save+4,0);w8(save+5,0);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0x8d,0xff);w32(save+0xbc,r32(save+0xbc)&~0x2000u);w16(save+0x34,0x30);w16(save+0x36,0x30);w16(save+0x6c,0x1000);
   for(int j=0;j<5;j++)w32(save+0x3ca0+j*4,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,0x5000);w32(save+0x18,1);w32(save+0x1c,1);w32(save+0x3f68+0x63*20+4,r32(save+0x3f68+0x63*20+4)|1);
   w16(p+0x1887a,0xc030);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;fprintf(stderr,"ENTER teaching scene at host %u\n",frame);save_state("pre-scene.state");
  }
  if(!p||!n64_pointer(pl)||r8(p+0x18875)!=0){run_frame();continue;}if(restored){if((r32(save+0xbc)&0x2000)&&!learned)learned=frame?frame:1;if(r8(save+0x20)==4&&!human)human=frame?frame:1;if(r8(save+0x8d)==0x32&&!dekuMask)dekuMask=frame?frame:1;}
  unsigned npc=0;for(unsigned q=r32(p+0x1ce4),j=0;n64_pointer(q)&&j<100;q=r32(q+0x12c),j++)if(r16(q)==0x1b5)npc=q;
  if(stage==1&&r16(p+0xa4)==0x63&&npc){stage=2;at=frame;if(record){video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50 -i pipe:0 -an -c:v libx264 -preset fast -crf 20 -threads 2 -pix_fmt yuv420p video.mp4","w");audio=fopen("capture.raw","wb");capture=1;}fprintf(stderr,"START host=%u npc=%x at %.1f %.1f %.1f\n",frame,npc,rf(npc+0x24),rf(npc+0x28),rf(npc+0x2c));for(int j=0;j<4;j++)originalSeqRow[j]=r32(0x800a5fe0+0x132ef0+0x63*16+j*4);}
  if(stage==2){
   unsigned gm=r8(p+0x1682e),ga=r16(p+0x16938);
   int freeCondition=learned&&human&&dekuMask&&r16(p+0xa4)==0x63&&r8(p+0x1f2c)==0&&gm==0&&r32(p+0x18840)>100;
   if(!freeCondition){idleCandidate=0;returnAt=0;returnDistance=0;}else if(!returnAt){if(!idleCandidate)idleCandidate=frame;if(frame>=idleCandidate+60){returnAt=frame;returnX=rf(pl+0x24);returnZ=rf(pl+0x2c);fprintf(stderr,"RETURN CONTROL h=%u at %.1f %.1f\n",frame,returnX,returnZ);}}
   if(returnAt){if(frame<returnAt+45)stick_x=18000;float dx=rf(pl+0x24)-returnX,dz=rf(pl+0x2c)-returnZ;returnDistance=sqrtf(dx*dx+dz*dz);}
   else if(!npc&&frame%75<6&&((ga!=9&&ga!=0x19)||gm==6||gm==7||gm==0x41||gm==0x42))buttons=1;
  }
  if(stage==2&&!npc){
   unsigned text=r16(p+0x16810),mode=r8(p+0x1682e),oca=r16(p+0x16936),action=r16(p+0x16938),quest=r32(save+0xbc),cameraId=r16(p+0x810),camera=r32(p+0x800+4*cameraId);
   if(frame%15==0||text!=lastText||mode!=lastMode){fprintf(trace,"%u,%u,%x,%u,%u,%u,%u,%x,%x,%x,%x,255,255,%u,%x,255,255,255,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n",frame,r32(p+0x18840),r16(p+0xa4),r8(p+0x186e0),r16(p+0x1f34),r8(p+0x1f2c),cameraId,text,mode,oca,action,r8(save+0x20),quest,rf(camera+0x5c),rf(camera+0x60),rf(camera+0x64),rf(camera+0x50),rf(camera+0x54),rf(camera+0x58),rf(camera+0xfc));fflush(trace);if(frame%100==0||text!=lastText||mode!=lastMode)fprintf(stderr,"STORY h=%u scene=%x cs=%u/%u msg=%04x mode=%x form=%u mask=%u\n",frame,r16(p+0xa4),r16(p+0x1f34),r8(p+0x1f2c),text,mode,r8(save+0x20),r8(save+0x8d));lastText=text;lastMode=mode;}
   sample_memory(p);run_frame();if(record&&frame%200==0)photograph(frame);if(returnAt&&frame>returnAt+90)break;continue;
  }
  if(stage==2&&npc){
   unsigned text=r16(p+0x16810),mode=r8(p+0x1682e),oca=r16(p+0x16936),action=r16(p+0x16938),anim=r8(npc+0x1ec),cue=r8(npc+0x1ed),cam=r16(p+0x810),quest=r32(save+0xbc),staff=r32(p+0x1680c),sb=255,ss=255,sp=255;
   if(n64_pointer(staff)){sb=r8(staff);ss=r8(staff+1);sp=r8(staff+2);}unsigned camera=r32(p+0x800+cam*4);
   if(stateOffset){unsigned entry=r32(npc+0x140),base=n64_pointer(entry)?r32(entry+0x10):0,state=n64_pointer(base)?base+stateOffset:0;
    if(n64_pointer(state)&&state+33024<=0x80800000u){unsigned phase=r32(state+4),elapsed=r32(state+0x10),active=r32(state+0x34),draws=r32(state+0x38),commands=r32(state+0x3c),errors=r32(state+0x80),stripped=r32(state+0x84),started=r32(state+0x88),resume=r32(state+0x4c),delay=r16(0x801fc920);if(shortenDelay&&!shortenedAt&&phase==2&&started&&elapsed>=2000){w16(0x801fc920,1);shortenedAt=frame;fprintf(stderr,"CONTINUATION FIXTURE: shortened remaining sequence delay at host%u; no recording allowed\n",frame);}if(phase<32)phaseMask|=1u<<phase;if(phase==1&&!phaseOneAt)phaseOneAt=frame;if(phase==2&&!phaseTwoAt)phaseTwoAt=frame;if(variant==3&&phase==2&&!stressAt)stressAt=frame;if(phase==4&&!phaseFourAt)phaseFourAt=frame;if(phase==4&&mode==0x1c&&!retryPrompt)retryPrompt=frame;
     if(r32(state+0x9c)>maxHeads)maxHeads=r32(state+0x9c);if(elapsed>maxElapsed)maxElapsed=elapsed;if(draws>maxDraw)maxDraw=draws;if(commands>maxCommands)maxCommands=commands;if(active>maxActive)maxActive=active;if(errors>maxScoreErrors)maxScoreErrors=errors;if(stripped>maxStripped)maxStripped=stripped;if(started)seqEverStarted=1;if(resume)resumeSeen=1;if((r8(0x801fc914)==99)&&delay>maxNativeDelay)maxNativeDelay=delay;
     if(frame%15==0||phase!=lastPhase){fprintf(enc,"%u,%u,%u,%u,%x,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%d,%d,%u,%u,%u\n",frame,r32(p+0x18840),phase,elapsed,r32(state),active,draws,commands,errors,stripped,started,resume,r8(0x801fc910)&0x80,r8(0x801fc914),delay,r32(0x801fc9f0),(int16_t)r16(0x801faff2),(int16_t)r16(0x801faffe),r8(0x801fc8db),r32(state+0x98),r32(state+0x9c));fflush(enc);}
     if(phase!=lastPhase||((phase==1||phase==2)&&frame%100==0))fprintf(stderr,"ENCORE h=%u phase=%u elapsed=%u draw=%u active=%u cmd=%u err=%u start=%u resume=%u seq=%u/%u delay=%u heads=%u/%u\n",frame,phase,elapsed,draws,active,commands,errors,started,resume,r8(0x801fc910)&0x80,r8(0x801fc914),delay,r32(state+0x98),r32(state+0x9c));
     if(record&&phase!=lastPhase&&phase<=4)photograph(frame);lastPhase=phase;
    }
   }

   if(action==9&&!demo){demo=frame;save_state("demo-start.state");}
   if(action==0x19&&!prompt){prompt=frame;save_state("prompt-start.state");}
   if((quest&0x2000)&&!learned)learned=frame;
   if(r8(save+0x20)==4&&!human)human=frame;
   if(r8(save+0x8d)==0x32&&!dekuMask)dekuMask=frame;
   if(frame%15==0||text!=lastText||mode!=lastMode||action!=lastAction||cue!=lastCue||cam!=lastCam||oca!=lastOca){
    fprintf(trace,"%u,%u,%x,%u,%u,%u,%u,%x,%x,%x,%x,%u,%u,%u,%x,%u,%u,%u,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n",frame,r32(p+0x18840),r16(p+0xa4),r8(p+0x186e0),r16(p+0x1f34),r8(p+0x1f2c),cam,text,mode,oca,action,anim,cue,r8(save+0x20),quest,sb,ss,sp,rf(camera+0x5c),rf(camera+0x60),rf(camera+0x64),rf(camera+0x50),rf(camera+0x54),rf(camera+0x58),rf(camera+0xfc));fflush(trace);
    if(frame%100==0||text!=lastText||mode!=lastMode||action!=lastAction||cue!=lastCue||cam!=lastCam||oca!=lastOca)fprintf(stderr,"SCENE h=%u g=%u cs=%u/%u cam=%u msg=%04x mode=%x oca=%x/%x anim=%u cue=%u form=%u quest=%x staff=%u/%u/%u pos=%.1f,%.1f,%.1f\n",frame,r32(p+0x18840),r16(p+0x1f34),r8(p+0x1f2c),cam,text,mode,oca,action,anim,cue,r8(save+0x20),quest,sb,ss,sp,rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c));
    lastText=text;lastMode=mode;lastAction=action;lastCue=cue;lastCam=cam;lastOca=oca;
   }
   if(!returnAt&&frame>at+90&&frame%75<6&&((action!=9&&action!=0x19)||mode==6||mode==7||mode==0x41||mode==0x42))buttons=1;
   if(variant==2&&retryPrompt){unsigned dt=frame-retryPrompt;if(dt>=120&&dt<120+6*35){unsigned note=(dt-120)/35,phase=(dt-120)%35;if(phase<10){if(note%3==0)right_x=-32767;else if(note%3==1)right_x=32767;else right_y=32767;cInputs++;}}}
   if(variant==3&&stressAt&&frame<stressAt+250){buttons=3;right_x=-32767;right_y=32767;cInputs++;}
   sample_memory(p);run_frame();if(right_x||right_y)fprintf(stderr,"CINPUT h=%u right=%d,%d native=%04x pressed=%04x\n",frame,right_x,right_y,r16(p+0x14),r16(p+0x20));if(record&&(frame%200==0||(demo&&frame==demo+120)||(prompt&&frame==prompt+90)))photograph(frame);
   if(variant==0&&prompt&&frame>prompt+200)break;if(variant==3&&stressAt&&frame>=stressAt+249)break;if(returnAt&&frame>returnAt+90)break;continue;
  }
  run_frame();
 }
 save_state("end.state");fclose(trace);fclose(enc);if(video)pclose(video);if(audio)fclose(audio);f=fopen("ram.bin","wb");fwrite(ram,1,8388608,f);fclose(f);f=fopen("proof.json","w");fprintf(f,"{\"variant\":%u,\"demoFrame\":%u,\"promptFrame\":%u,\"songLearnedFrame\":%u,\"humanFrame\":%u,\"dekuMaskFrame\":%u,\"CInputFrames\":%u,\"minFree\":%u,\"failedFrames\":%u,\"videoFrames\":%zu,\"audioFrames\":%zu}",variant,demo,prompt,learned,human,dekuMask,cInputs,min_free,failed_frames,video_frames,audio_frames);fclose(f);if(stateOffset){unsigned restoredRow=1;for(int j=0;j<4;j++)if(originalSeqRow[j]!=r32(0x800a5fe0+0x132ef0+0x63*16+j*4))restoredRow=0;f=fopen("encore-proof.json","w");fprintf(f,"{\"stateOffset\":%u,\"phaseMask\":%u,\"phaseOneHost\":%u,\"phaseTwoHost\":%u,\"phaseFourHost\":%u,\"maxElapsedMs\":%u,\"maxActiveFrames\":%u,\"maxDrawFrames\":%u,\"maxCommands\":%u,\"maxScoreErrors\":%u,\"strippedInputFrames\":%u,\"sequenceStarted\":%u,\"nativeResume\":%u,\"maxNativeDelay\":%u,\"sequenceRowRestored\":%u,\"cache0\":%d,\"cache1\":%d,\"loadStatus99\":%u,\"maxHeads\":%u}",stateOffset,phaseMask,phaseOneAt,phaseTwoAt,phaseFourAt,maxElapsed,maxActive,maxDraw,maxCommands,maxScoreErrors,maxStripped,seqEverStarted,resumeSeen,maxNativeDelay,restoredRow,(int16_t)r16(0x801faff2),(int16_t)r16(0x801faffe),r8(0x801fc8db),maxHeads);fclose(f);}unsigned ep=play();f=fopen("return-proof.json","w");fprintf(f,"{\"returnControlHost\":%u,\"movementDistance\":%.3f,\"finalScene\":%u,\"finalCutsceneState\":%u,\"finalMessageMode\":%u,\"finalForm\":%u,\"finalQuestItems\":%u,\"finalDekuMask\":%u,\"CInputFrames\":%u,\"continuationDelayShortenedHost\":%u}",returnAt,returnDistance,ep?r16(ep+0xa4):255,ep?r8(ep+0x1f2c):255,ep?r8(ep+0x1682e):255,r8(save+0x20),r32(save+0xbc),r8(save+0x8d),cInputs,shortenedAt);fclose(f);retro_unload_game();retro_deinit();free(data);return (demo||prompt||returnAt)&&!failed_frames?0:10;
}
