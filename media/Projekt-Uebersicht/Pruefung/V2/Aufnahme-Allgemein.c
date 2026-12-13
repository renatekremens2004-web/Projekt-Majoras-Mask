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
static unsigned frame, buttons, fmt;
static const char*kind;
static unsigned depart;
static unsigned settledAt, routePoint;
static void save_state(const char *name){size_t n=retro_serialize_size();void *b=malloc(n);if(retro_serialize(b,n)){FILE*f=fopen(name,"wb");fwrite(b,1,n,f);fclose(f);}free(b);}
static int stick_x, stick_y, right_x,right_y;
static FILE *video, *audio;
static int capture;
static size_t video_frames, audio_frames;
static const struct retro_core_option_v2_definition* defaults;
static unsigned char pixels[960*720*3];
#include "native_hardware_720.h"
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
 if(strstr(v->key,"-43screensize"))v->value="960x720";
 if(strstr(v->key,"-EnableNativeResFactor"))v->value="0";
 if(strstr(v->key,"-ThreadedRenderer"))v->value="False";
 if(strstr(v->key,"-aspect"))v->value="4:3";
 if(strstr(v->key,"-BilinearMode"))v->value="standard";
 if(strstr(v->key,"-FrameDuping"))v->value="True";
 return v->value!=NULL;}
 default:return false;
 }}
static void vid(const void *src,unsigned w,unsigned h,size_t pitch){
 if(!src||!w||!h||!capture||frame%3)return;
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

static unsigned objectOverflowFrames,objectMaxUsed,objectCapacity;
static unsigned min_free=0xffffffffu,min_largest=0xffffffffu,max_room,failed_frames,samples;
static void sample_memory(unsigned p) {
 unsigned ob=p+0x17d88,begin=r32(ob),poolEnd=r32(ob+4),last=0;
 for(unsigned j=r8(ob+9);j<r8(ob+8)&&j<35;j++){unsigned e=ob+12+j*68,start=r32(e+4),size=r32(e+16);if(n64_pointer(start)&&size<0x300000&&start+size>last)last=start+size;}
 if(n64_pointer(begin)&&n64_pointer(poolEnd)&&last>=begin){unsigned used=last-begin;if(used>objectMaxUsed)objectMaxUsed=used;objectCapacity=poolEnd-begin;if(last>poolEnd)objectOverflowFrames++;}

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
static void run_frame(void) {
 unsigned sound_index=r8(0x801d3da0);
 retro_run();
 unsigned end=r8(0x801d3da0);
 for(;sound_index!=end;sound_index=(sound_index+1)&255) {
  unsigned e=0x801f6000+20*sound_index,id=r16(e);
  if(id==0x20ed||id==0x2036||id==0x2837||id==0x28e1||id==0x28a7||id==0x28d5) {
   unsigned gain=r32(e+0x10),pitch=r32(e+0x0c);
   if(n64_pointer(gain)&&n64_pointer(pitch))
    fprintf(stderr,"SFX f=%u id=%04x gain=%.3f pitch=%.3f\n",frame,id,rf(gain),rf(pitch));
  }
 }
 if(capture&&frame%3==0) {
  if(fwrite(pixels,1,sizeof pixels,video)!=sizeof pixels) exit(9);
  video_frames++;
 }
}
static void crash(int sig){void* calls[32];int n=backtrace(calls,32);backtrace_symbols_fd(calls,n,2);_exit(128+sig);}

int main(int argc,char**argv){
 kind=getenv("SHOT_KIND");if(!kind)kind="";if(argc<4)return 64;unsigned room=atoi(argv[2]),scene=strtoul(argv[3],0,16),entrance=argc>4?strtoul(argv[4],0,16):0x8c00;
 retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();start_graphics();FILE*f=fopen(argv[1],"rb");fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);void*data=malloc(n);fread(data,1,n,f);fclose(f);struct retro_game_info game={.path=argv[1],.data=data,.size=n};if(!retro_load_game(&game))return 2;if(hardware.context_reset)hardware.context_reset();retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
 unsigned stage=0,at=0,save=0x1e6ef0,pat=0,hit=0,repeated=0,stageFrame=0;
 if(getenv("RESUME_STATE")){FILE*f=fopen(getenv("RESUME_STATE"),"rb");if(!f)return 71;fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);void*d=malloc(n);fread(d,1,n,f);fclose(f);if(!retro_unserialize(d,n))return 72;free(d);ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);stage=2;at=0;capture=1;video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50/3 -i pipe:0 -an -c:v libx264 -preset fast -crf 20 -threads 2 -pix_fmt yuv420p native.mp4","w");audio=fopen("audio.raw","wb");fprintf(stderr,"RESUMED fresh same-session state\n");}

 for(frame=0;frame<(argc>8?atoi(argv[8]):3400);frame++){
  unsigned p=frame>120?play():0,pl=p?r32(p+0x1ccc):0;buttons=0;stick_x=stick_y=right_x=right_y=0; if(frame%500==0)fprintf(stderr,"BOOT f=%u p=%x scene=%x room=%u stage=%u\n",frame,p,p?r16(p+0xa4):255,p?r8(p+0x186e0):255,stage);
  if(p&&stage==0&&frame>330){
   w32(save+0x1c,1);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0x20,argc>9?atoi(argv[9]):2);w8(save+0x21,0);w8(save+5,0);
   for(int j=0;j<5;j++)w32(save+0x3ca0+j*4,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,argc>12?strtoul(argv[12],0,16):0x8000);if(argc>12){unsigned tod=strtoul(argv[12],0,16);w32(save+0x10,tod<0x4000||tod>=0xc000);}w32(save+0x18,1);w8(save+0x38,1);w8(save+0x39,0);w8(save+0x40,1);w8(save+0x71,1);if(argc>11&&atoi(argv[11]))w8(save+0x73,3);w8(save+0xa1,!strcmp(kind,"spider")?30:0);if(!strcmp(kind,"spider")){w8(save+0x4d,1);w8(save+0x5d,1);w32(save+0xb8,r32(save+0xb8)|1);w32(save+0xec0,0);}w16(save+0x34,0x100);w16(save+0x36,0xe0);w16(save+0x6c,1);w8(save+0x4c,0x4d);w32(save+0xb8,2<<12);w8(save+0xefa,0xc0);w8(save+0xefb,7);if(!strcmp(kind,"burger"))w32(save+0xf8+0x49*0x1c+0xc,128);if(scene==0x38)w8(save+0xf2f,!strcmp(kind,"island")?0:128);
   w16(p+0x1887a,entrance);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;stageFrame=frame;
  }
  if(p&&n64_pointer(pl)&&stage==1&&r16(p+0xa4)==scene&&r8(p+0x186e0)==room&&frame>stageFrame+(scene==1?0:scene==0x38?120:800)){
    if(scene==1)w8(p+0x18875,0);if(argc>7)for(int k=0;k<3;k++){unsigned off=k==0?0x24:k==1?8:0x108;wf(pl+off,atof(argv[5]));wf(pl+off+4,atof(argv[6]));wf(pl+off+8,atof(argv[7]));}w16(pl+0x32,!strcmp(kind,"raab")||!strcmp(kind,"burger")?0x8000:!strcmp(kind,"bernd")?0xda00:0);if(getenv("START_YAW"))w16(pl+0x32,atoi(getenv("START_YAW")));w16(pl+0xbe,r16(pl+0x32));if(room==7&&scene==0x49){w32(p+0x1e6c,r32(p+0x1e6c)|128);w32(p+0x1e70,r32(p+0x1e70)|128);}stage=4;stageFrame=frame;
  }
  if(stage==4&&frame<stageFrame+120){if(frame>stageFrame+40&&frame<stageFrame+46)buttons=1<<12;}
  if(stage==4&&frame>=stageFrame+120){ at=frame;stage=2;capture=1;video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50/3 -i pipe:0 -an -c:v libx264 -preset fast -crf 20 -threads 2 -pix_fmt yuv420p native.mp4","w");audio=fopen("audio.raw","wb");
  }
  if(p&&stage==2){
   unsigned dt=frame-at;
   if(argc>11&&atoi(argv[11])&&room==7){w8(save+0xf5a,r8(save+0xf5a)|1);w32(p+0x1e68,r32(p+0x1e68)|(1u<<27));}
   if(!strcmp(kind,"frog")){
    unsigned helper=0,e=0;for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c)){if(r16(q)==0x65)e=q;if(r16(q)==0x52&&r16(q+0x1c)==6)helper=q;}
    if(e&&helper&&r32(helper+0x1b0)==0&&dt>60){float dist=hypotf(rf(pl+0x24)-rf(e+0x24),rf(pl+0x2c)-rf(e+0x2c));if(dist>60)toward(p,pl,rf(e+0x24),rf(e+0x2c),24000);buttons=(1<<12)|(dt%45<5?2:0);}
   }
   if(!strcmp(kind,"burger")&&!(r8(save+0xf5a)&1)){toward(p,pl,-1830,-2155,22000);if(dt%75<6)buttons=1;}
   if(!strcmp(kind,"bernd")||!strcmp(kind,"raab")){
    unsigned npc=0;for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if((!strcmp(kind,"bernd")&&r16(q)==0x29)||(!strcmp(kind,"raab")&&r16(q)==0x31&&r16(q+0x1c)==8))npc=q;
    if(npc&&dt>40){float dist=hypotf(rf(pl+0x24)-rf(npc+0x24),rf(pl+0x2c)-rf(npc+0x2c));if(!r16(p+0x16810)&&dist>65)toward(p,pl,rf(npc+0x24),rf(npc+0x2c),16000);if(dt%100<6)buttons=1;if(dt<150)buttons|=1<<12;if(dt%100==0)fprintf(stderr,"TALK npc=%x dist=%.1f text=%x camera=%u\n",npc,dist,r16(p+0x16810),r16(p+0x810));}
   }
   if(!strcmp(kind,"island")&&r16(p+0xa4)==0x38&&dt>100){toward(p,pl,-5790,637,32767);if(dt%150<6)buttons=1;}
   if(!strcmp(kind,"spider")){
    unsigned n=0,f=getenv("SPIDER_FLAG")?atoi(getenv("SPIDER_FLAG")):15;
    for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x40&&(r16(q+0x1c)&31)==f)n=q;
    if(n){float dx=rf(pl+0x24)-rf(n+0x24),dz=rf(pl+0x2c)-rf(n+0x2c),dist=hypotf(dx,dz);if(dt>70)buttons=1<<12;
     if(dt>250&&dt%125<55)right_x=-32767;
     if(dt%50==0)fprintf(stderr,"SPIDER flag=%u f=%u xyz=%.1f,%.1f,%.1f dist=%.1f target=%x hp=%u phase=%u tokens=%u\n",f,frame,rf(n+0x24),rf(n+0x28),rf(n+0x2c),dist,r32(pl+0x730),r32(n+0x1dc),r32(n+0x1d4),r32(save+0xec0)&65535);
    }
   }
   if((!strcmp(kind,"deep")||!strcmp(kind,"island"))&&r16(p+0xa4)==2&&dt>30){unsigned e=0;for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x25)e=q;if(e){buttons=(1<<12)|((rf(pl+0x28)<-10&&rf(pl+0x28)>-120&&dt%100<6)?2:0);float dist=hypotf(rf(pl+0x24)-rf(e+0x24),rf(pl+0x2c)-rf(e+0x2c));if(rf(pl+0x28)<-2300){
 if(dist>470)toward(p,pl,rf(e+0x24),rf(e+0x2c),32767);
 buttons=(1<<12)|(dist<600&&dt%110<48?2:0);
 }if(dt%50==0)fprintf(stderr,"OCTO f=%u dist=%.1f target=%x phase=%u hp=%u action=%x pos=%.1f,%.1f,%.1f\n",frame,dist,r32(pl+0x730),r32(e+0x144),r32(e+0x148),r32(e+0x13c),rf(e+0x24),rf(e+0x28),rf(e+0x2c));}}

   if(dt==100||dt==500||dt==1000||dt==1500||dt==1800||dt==2200){save_state("start.state");char shot[64];sprintf(shot,"shot-%u.ppm",dt);FILE*q=fopen(shot,"wb");fprintf(q,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,q);fclose(q);}
   for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x52&&r16(q+0x1c)<5)pat=q;
   if(!strcmp(kind,"burger")&&pat&&r32(pat+0x1b0)==0&&dt>120&&(room!=7||r8(save+0xf5a)&1)&&(dt<600||room==7)){float distance=hypotf(rf(pl+0x24)-rf(pat+0x24),rf(pl+0x2c)-rf(pat+0x2c));unsigned role=r16(pat+0x1c);if(distance>(role==1?165:95))toward(p,pl,rf(pat+0x24),rf(pat+0x2c),32760);if(distance<(role==1?205:130))buttons=dt%75<6?1:0;}
   if(scene==0x5f&&pat&&r32(pat+0x1b0)==9&&rf(pl+0x28)>2300)toward(p,pl,0,0,32760);
   if(dt>260&&dt%100<6&&r16(p+0x16810))buttons=1;
   if(argc>10&&atoi(argv[10])&&!repeated&&room==8&&pat&&r32(pat+0x1b0)==9&&dt>1350){fprintf(stderr,"QA transition to second Patrick encounter\n");w16(p+0x1887a,0x8c10);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;stageFrame=frame;room=0;repeated=1;pat=0;}
   if(dt%100==0)fprintf(stderr,"INPUT sticks=%d,%d buttons=%x flags=%x,%x,%x yaw=%d\n",stick_x,stick_y,buttons,r32(pl+0xa6c),r32(pl+0xa70),r32(pl+0xa74),(int16_t)r16(pl+0xbe));
   if(dt%100==0){fprintf(stderr,"STATE f=%u room=%u pos=%.1f,%.1f,%.1f msg=%x mode=%x camera=%u flags=%x/%x pat=%x state=%u\n",frame,r8(p+0x186e0),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),r16(p+0x16810),r8(p+0x1682e),r16(p+0x810),r8(save+0xf59),r8(save+0xf5a),pat,pat?r32(pat+0x1b0):0);fprintf(stderr,"AUDIO seq=%x font99=%x inventoryIce=%x fanfare=%x\n",r8(0x801fc914),r16(0x800a5fe0+0x132cd0+198),r8(save+0x73),r8(0x801fca74));sample_memory(p);
    for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x52&&r16(q+0x1c)>=5&&r16(q+0x1c)<7){unsigned st=q+0x1b0,o=r32(st+136);fprintf(stderr,"OWL f=%u role=%u phase=%u timer=%u bird=%x xyz=%.1f,%.1f,%.1f yaw=%d pitch=%d roll=%d oldBgm=%x delay=%u hud=%u\n",frame,r16(q+0x1c),r32(st),r32(st+24),o,o?rf(o+0x24):0,o?rf(o+0x28):0,o?rf(o+0x2c):0,o?(int16_t)r16(o+0xbe):0,o?(int16_t)r16(o+0xbc):0,o?(int16_t)r16(o+0xc0):0,r32(st+112),r32(st+116),r16(save+0x3f22));}
   }
  }
  if(stage==2&&getenv("QA_COMMANDS")){FILE*input=fopen(getenv("QA_COMMANDS"),"r");if(input){unsigned extra;float x,z,speed;if(fscanf(input,"%u %f %f %f",&extra,&x,&z,&speed)==4){buttons|=extra;if(speed>0&&p&&n64_pointer(pl))toward(p,pl,x,z,speed);}fclose(input);}}
  run_frame();
 }
 fprintf(stderr,"MEMORY samples=%u minFree=%u minLargest=%u arenaFailures=%u objectOverflowFrames=%u maxObjectsBytes=%u objectCapacity=%u\n",samples,min_free,min_largest,failed_frames,objectOverflowFrames,objectMaxUsed,objectCapacity);if(video)pclose(video);if(audio)fclose(audio);FILE*dump=fopen("ram.bin","wb");fwrite(ram,1,0x800000,dump);fclose(dump);retro_unload_game();retro_deinit();return capture&&samples>=3?0:70;
}
