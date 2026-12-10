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
 if(strstr(v->key,"-EnableNativeResFactor"))v->value="1";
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


 unsigned stage=0,at=0,save=0x1e6ef0;
 unsigned entry_count=0, slide_count=0;
 int start_inside=getenv("JABU_INSIDE")!=NULL;
 int inspect=getenv("JABU_INSPECT")!=NULL;
 int talk=getenv("JABU_TALK")!=NULL;
 unsigned seen_text=0, finished_talk=0, music_seen=0, music_restored=0;
 for(frame=0;frame<total;frame++){
  unsigned p=frame>120?play():0;
  buttons=0;stick_x=stick_y=right_x=0;
  unsigned scene=p?r16(p+0xa4):0xffff;
  unsigned pl=p?r32(p+0x1ccc):0;
  unsigned msg=p+0x490c;
  if(scene==1&&r32(0x1d8ed0+86*16+4)==2466)music_seen=1;
  if(music_seen&&scene==0x37&&r32(0x1d8ed0+86*16+4)==0)music_restored=1;
  if(frame%100==0&&music_seen)fprintf(stderr,"PRIVATE_MUSIC seen=%u restored=%u rom=%x size=%u fontmap=%x\n",music_seen,music_restored,r32(0x1d8ed0+86*16),r32(0x1d8ed0+86*16+4),r16(0x1d8cb0+86*2));
  if(p&&stage==0&&frame>330){
   w32(save+0x1c,variant);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);
   w8(save+0x20,2);w8(save+0x21,0);w8(save+5,0);
   w8(save+0x99,0x34);
   w32(save+0x3ca0,0);w32(save+0x3ca4,0);w32(save+0x3ca8,0);w32(save+0x3cac,0);w32(save+0x3cb0,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);
   w32(save+0x14,0);w32(save+0x10,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,0x8000);w32(save+0x18,variant);
   w16(save+0x34,0x30);w16(save+0x36,0x30);w16(save+0x6c,1);w32(save+0xb8,2<<12);
   w16(save+0x3a,0);
   w16(p+0x1887a,start_inside?0x1000:0x1200);w8(p+0x1887f,2);w8(p+0x18875,20);
   stage=1;
  }
  if(!p||!n64_pointer(pl)||r8(p+0x18875)!=0){run_frame();continue;}
  if(stage==1&&(scene==0x37||scene==1)){
   stage=scene==0x37?2:3;at=frame;
   fprintf(stderr,"START f=%u scene=%x day=%u x %.1f y %.1f z %.1f\n",frame,scene,r32(save+0x18),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c));
   if(record){
    video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50 -i pipe:0 -an -c:v libx264 -preset fast -crf 18 -threads 3 -pix_fmt yuv420p video.mp4","w");
    audio=fopen("capture.raw","wb");if(!video||!audio)return 6;capture=1;
   }
  }
  if(stage==2&&scene==1){
   stage=3;at=frame;entry_count++;
   fprintf(stderr,"ENTER f=%u x=%f y=%f z=%f\n",frame,rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c));
  }
  if((stage==3||stage==4||stage==5)&&scene==0x37){
   stage=6;at=frame;
   fprintf(stderr,"EXIT f=%u x=%f y=%f z=%f\n",frame,rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c));
  }
  if(scene==0x37||scene==1){
   sample_memory(p);
   if(frame%35==0) fprintf(stderr,"FRAME %u s=%u scene=%x x=%.1f y=%.1f z=%.1f speed=%.1f bg=%x action=%x mode=%x player=%x cs=%d day=%u\n",
     frame,stage,scene,rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),rf(pl+0x70),r16(pl+0x90),r32(pl+0x674),r8(msg+0x11f22),r32(pl+0xa6c),(int16_t)r16(0x801be3e0),r32(save+0x18));
  }
  if(stage==2&&frame>at+105){
   if(frame==at+112) buttons=2;
   if(frame>at+145)toward(p,pl,-520,504,23500);
  }
  if(stage==3&&scene==1&&frame>at+140){
   if(rf(pl+0x2c)>35)toward(p,pl,0,0,30000);
   else{stage=4;at=frame;fprintf(stderr,"LAND f=%u x=%.1f y=%.1f z=%.1f\n",frame,rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c));}
  }
  if(stage==4&&frame>at+120){
   if(rf(pl+0x24)<32)toward(p,pl,40,rf(pl+0x2c),30000);
   else{stage=5;at=frame;}
  }
  if(stage==5){
   if(rf(pl+0x2c)<660)toward(p,pl,40,710,30000);
   else{stage=6;at=frame;fprintf(stderr,"SEAM_RETURN f=%u x=%.1f y=%.1f z=%.1f\n",frame,rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c));}
  }
  if(stage==6&&frame>at+60){
   capture=0;if(video){pclose(video);video=0;}if(audio){fclose(audio);audio=0;}
   w16(p+0x1887a,0x1200);w8(p+0x1887f,2);w8(p+0x18875,20);stage=7;at=frame;
  }
  if(stage==7&&scene==0x37&&frame>at+100)break;
  if(stage==5&&frame%150==0) {
   unsigned wall=r32(pl+0x7c),header=r32(p+0x830),vertices=r32(header+16);
   if(n64_pointer(wall)) {
    fprintf(stderr,"WALL");
    for(int j=0;j<8;j++)fprintf(stderr," %d",(int16_t)r16(wall+j*2));
    for(int j=0;j<3;j++) {
     unsigned vertex=vertices+6*(r16(wall+2+j*2)&8191);
     fprintf(stderr," [%d %d %d]",(int16_t)r16(vertex),(int16_t)r16(vertex+2),(int16_t)r16(vertex+4));
    }
    fprintf(stderr,"\n");
   }
  }
  if(stage==6&&frame>at+140)break;
  run_frame();
 }
 if(video&&pclose(video))return 9;
 if(audio)fclose(audio);
 fprintf(stderr,"RESULT stage=%u entered=%u slide=%u min_free=%u failed=%u\n",stage,entry_count,slide_count,min_free,failed_frames);
 retro_unload_game();retro_deinit();free(data);
 fprintf(stderr,"MUSIC_RESTORE seen=%u restored=%u\n",music_seen,music_restored);
 if(talk)fprintf(stderr,"DIALOGUE seen=%u finished=%u\n",seen_text,finished_talk);
 return stage==7&&music_seen&&music_restored&&!failed_frames?0:10;
}
