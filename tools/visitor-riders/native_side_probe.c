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
static unsigned voiceEvents, wrongVoicePitch;
static unsigned settledAt, routePoint;
static void save_state(const char *name){size_t n=retro_serialize_size();void *b=malloc(n);if(retro_serialize(b,n)){FILE*f=fopen(name,"wb");fwrite(b,1,n,f);fclose(f);}free(b);}
static int stick_x, stick_y, right_x;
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
static int16_t input(unsigned p,unsigned dev,unsigned idx,unsigned id){if(p)return 0;if(dev==RETRO_DEVICE_ANALOG&&idx==RETRO_DEVICE_INDEX_ANALOG_RIGHT)return id==0?right_x:0;if(dev==RETRO_DEVICE_ANALOG&&idx==RETRO_DEVICE_INDEX_ANALOG_LEFT)return id==1?stick_y:stick_x;if(dev!=RETRO_DEVICE_JOYPAD)return 0;return id==RETRO_DEVICE_ID_JOYPAD_MASK?buttons:id<16&&((buttons>>id)&1);}
static unsigned play(void){
 if(frame>400)for(unsigned q=0x200000;q<0x780000;q+=8)
  if(r32(q+0x800)==(0x80000000u|(q+0x220))&&r16(q+0xa4)==0x27&&r32(q+0x1ccc)>>24==0x80)return q;
 static unsigned p;
 if(p&&r32(p+0x800)==(0x80000000u|(p+0x220))&&r32(p+0x1ccc)>>24==0x80)return p;
 for(p=0x200000;p<0x780000;p+=8)if(r32(p+0x800)==(0x80000000u|(p+0x220))&&r16(p+0xa4)<0x72&&r32(p+0x1ccc)>>24==0x80)return p;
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
static void run_frame(void) {
 unsigned sound_index=r8(0x801d3da0);
 retro_run();
 unsigned end=r8(0x801d3da0);
 for(;sound_index!=end;sound_index=(sound_index+1)&255) {
  unsigned e=0x801f6000+20*sound_index,id=r16(e);
  if(id==0x20ed||id==0x2036||id==0x2837||id==0x28e1||id==0x28a7||id==0x28d5||(id>=0x6854&&id<=0x6857)||(id>=0x687c&&id<=0x687e)) {
   unsigned gain=r32(e+0x10),pitch=r32(e+0x0c);
   if(n64_pointer(gain)&&n64_pointer(pitch))
    {fprintf(stderr,"SFX f=%u id=%04x gain=%.3f pitch=%.3f\n",frame,id,rf(gain),rf(pitch));if((id>=0x6854&&id<=0x6857)||(id>=0x687c&&id<=0x687e)){voiceEvents++;if(fabsf(rf(pitch)-.6f)>.001f)wrongVoicePitch++;}}
  }
 }
 if(capture) {
  if(fwrite(pixels,1,sizeof pixels,video)!=sizeof pixels) exit(9);
  video_frames++;
 }
}
static void crash(int sig){void* calls[32];int n=backtrace(calls,32);backtrace_symbols_fd(calls,n,2);_exit(128+sig);}
int main(int argc,char **argv){
 signal(SIGSEGV,crash);
 if(argc!=5)return 64;
 const unsigned variant=atoi(argv[2]), record=atoi(argv[3]), total=atoi(argv[4]);
 retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);
 retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);
 retro_init();start_graphics();
 FILE *file=fopen(argv[1],"rb");if(!file)return 2;
 fseek(file,0,SEEK_END);size_t n=ftell(file);rewind(file);
 void *data=malloc(n);if(fread(data,1,n,file)!=n)return 3;fclose(file);
 struct retro_game_info game={.path=argv[1],.data=data,.size=n};
 if(!retro_load_game(&game))return 4;
 if(hardware.context_reset)hardware.context_reset();
 retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
 retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
 fprintf(stderr,"SYSTEM RAM %zu\n",retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM));
 if(!ram||retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)!=8388608)return 5;




 unsigned seenText=0,stage=0,at=0,save=0x1e6ef0,choiceAt=0,got=0;unsigned introChoice=0;unsigned sideAt=0,inspectHorse=0;unsigned day=variant?2:1,product=0,sceneIds[2]={0x6a,0x6a},entries[2]={0xce00,0xce40};
 unsigned firstFrame=0;
 if(getenv("VISITOR_RESTORE")){FILE*sf=fopen(getenv("VISITOR_RESTORE"),"rb");if(!sf)return 68;fseek(sf,0,SEEK_END);size_t sn=ftell(sf);rewind(sf);void*sb=malloc(sn);fread(sb,1,sn,sf);fclose(sf);if(!retro_unserialize(sb,sn))return 69;free(sb);ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);stage=2;at=3500;firstFrame=3500;capture=1;video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50 -i pipe:0 -an -c:v libx264 -preset fast -crf 18 -threads 2 -pix_fmt yuv420p video.mp4","w");audio=fopen("capture.raw","wb");}
 for(frame=firstFrame;frame<total;frame++){
  unsigned p=frame>120?play():0,pl=p?r32(p+0x1ccc):0;buttons=0;stick_x=stick_y=right_x=0;
  if(p&&stage==0&&frame>330){
   w8(save+0x20,4);w8(save+0x21,0);w8(save+4,0);w8(save+5,0);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0x82,0x12);w8(save+0x94,0x3c);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,variant&1);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,(variant&1)?0xf000:0x8000);w32(save+0x18,day);w32(save+0x1c,day);w16(save+0x34,0x30);w16(save+0x36,0x30);w16(save+0x6c,0x1001);w16(save+0x3a,250);w8(save+0x71,1);w8(save+0xa1,99);w32(save+0xb8,1<<12);w8(save+0xf0e,r8(save+0xf0e)|1);w8(save+0xf17,r8(save+0xf17)|0x80);w8(save+0xf5b,(r8(save+0xf5b)&~0x40)|(variant?0x40:0));
   w16(p+0x1887a,entries[variant]);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;
  }
  if(!p||!n64_pointer(pl)||r8(p+0x18875)!=0){run_frame();continue;}
  unsigned npc=0;for(unsigned q=r32(p+0x1ce4),j=0;n64_pointer(q)&&j<100;q=r32(q+0x12c),j++)if(r16(q)==0x67)npc=q;
  if(variant&&stage==1&&r16(p+0xa4)==0x6a&&frame>700){if(frame%90<6)buttons=1;if(frame%100==0)fprintf(stderr,"INTRO f=%u cs=%u frame=%u msg=%x mode=%x end=%x choice=%u num=%u\n",frame,r8(p+0x1f2c),r16(p+0x1f34),r16(p+0x16810),r8(p+0x1682e),r8(p+0x1692c),r8(p+0x1692d),r8(p+0x1692e));}
  if(variant&&stage==1&&r16(p+0x16810)==0x33bd&&r8(p+0x1682e)==0x42){if(!introChoice)introChoice=frame;buttons=0;if(r8(p+0x1692d)==0&&frame<introChoice+45)stick_y=24000;if(frame>introChoice+50&&frame%90<6)buttons=1;}else if(r16(p+0x16810)!=0x33bd)introChoice=0;
  if(stage==1&&r16(p+0xa4)==sceneIds[variant]&&npc&&frame>700){
   at=frame;stage=2;
   if(record&&!capture){video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50 -i pipe:0 -an -c:v libx264 -preset fast -crf 18 -threads 3 -pix_fmt yuv420p video.mp4","w");audio=fopen("capture.raw","wb");capture=1;}
  }
  if(stage==2&&npc){
   if(frame>=3500){
    if(!sideAt){sideAt=frame;save_state("before-side.state");for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c)){if(r16(q)==0xd&&r16(q+0x1c)==0x13)inspectHorse=q;w32(q+0x138,0x800a6084);if(r16(q)==0||r16(q)==0x215)w32(q+0x13c,0);}}
    if(inspectHorse){unsigned cam=r32(p+0x800+4*r16(p+0x810));float yaw=(int16_t)r16(inspectHorse+0xbe)*(float)(M_PI/32768.),xx=rf(inspectHorse+0x24),yy=rf(inspectHorse+0x28),zz=rf(inspectHorse+0x2c),sn=sinf(yaw),cs=cosf(yaw);w16(cam+0x142,0xa);w16(cam+0x144,0);wf(cam+0xfc,55);for(int j=0;j<2;j++){unsigned a=cam+(j?0x74:0x5c);wf(a,xx-cs*115+sn*60);wf(a+4,yy+78);wf(a+8,zz+sn*115+cs*60);}wf(cam+0x50,xx-sn*10);wf(cam+0x54,yy+54);wf(cam+0x58,zz-cs*10);}
   }

   unsigned text=r16(p+0x16810),mode=r8(p+0x1682e);if(npc)seenText++;if(frame%50==0)fprintf(stderr,"BAR f=%u day=%u sc=%x sched=%u npc=%x pos=%.0f %.0f %.0f pl=%.0f %.0f %.0f msg=%x mode=%x end=%x choice=%u num=%u rupees=%u bottle=%x\n",frame,r32(save+0x18),r16(p+0xa4),r8(npc+0x1d8),npc,rf(npc+0x24),rf(npc+0x28),rf(npc+0x2c),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),text,mode,r8(p+0x1692c),r8(p+0x1692d),r8(p+0x1692e),r16(save+0x3a),r8(save+0x82));
   if(frame>at+80&&frame%90<6&&frame<3500)buttons=1;if(!variant&&mode==0&&frame<at+400)toward(p,pl,rf(npc+0x24),rf(npc+0x2c)+80,18000);

   if(mode==0x42&&(text==12154||text==0x2b0a)){
    if(!choiceAt)choiceAt=frame;
    if(frame>=choiceAt+15&&frame<choiceAt+23)stick_y=24000;
    if(frame>=choiceAt+40&&frame<choiceAt+48)buttons=1;
    if(frame<choiceAt+40&&!(frame>=choiceAt+15&&frame<choiceAt+23))buttons=0;
   }else if(text==12155||text==0x2b0b){
    if(mode==0x42){if(!choiceAt||choiceAt+50<frame){choiceAt=frame;}if(product&&frame>=choiceAt+15&&frame<choiceAt+23)stick_y=24000;if(frame>=choiceAt+40&&frame<choiceAt+48)buttons=1;if(frame<choiceAt+40&&!(frame>=choiceAt+15&&frame<choiceAt+23))buttons=0;}
   }else if(mode==0)choiceAt=0;

   sample_memory(p);
   if(r8(save+0x82)!=0x12&&!got){got=frame;fprintf(stderr,"PURCHASE rupees=%u bottle=%x at=%u\n",r16(save+0x3a),r8(save+0x82),frame);}
   if(record&&frame%200==0){char name[80];snprintf(name,sizeof name,"frame-%u.ppm",frame);FILE*f=fopen(name,"wb");fprintf(f,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,f);fclose(f);}
   if(got&&frame>got+250)break;
  }
  run_frame();if(buttons){unsigned pp=play();fprintf(stderr,"INPUT f=%u retro=%x cur=%x press=%x raw=%x\n",frame,buttons,r16(pp+0x14),r16(pp+0x20),r16(pp+0x1c));}
 }
 FILE*f=fopen("proof.json","w");fprintf(f,"{\"encounter\":%u,\"textFrames\":%u,\"progressFlag\":%u,\"minFree\":%u,\"failedFrames\":%u}",variant,seenText,(r8(save+0xf5b)&0x40)!=0,min_free,failed_frames);fclose(f);f=fopen("voices-native.json","w");fprintf(f,"{\"voiceEvents\":%u,\"wrongPitchEvents\":%u,\"expectedPitch\":0.6}",voiceEvents,wrongVoicePitch);fclose(f);
 f=fopen("ram.bin","wb");fwrite(ram,1,8388608,f);fclose(f);if(video)pclose(video);if(audio)fclose(audio);retro_unload_game();retro_deinit();free(data);return seenText&&!failed_frames?0:10;
}
