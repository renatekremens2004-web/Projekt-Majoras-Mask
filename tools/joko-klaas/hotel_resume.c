#include "libretro.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
#include <math.h>
static uint8_t *ram;
static unsigned frame, buttons, fmt;
static void save_state(const char *name){size_t n=retro_serialize_size();void *b=malloc(n);if(retro_serialize(b,n)){FILE*f=fopen(name,"wb");fwrite(b,1,n,f);fclose(f);}free(b);}
static int stick_x, stick_y, right_x;
static FILE *video, *audio;
static int capture;
static const struct retro_core_option_v2_definition* defaults;
static unsigned char pixels[1280*960*3];
#include "/tmp/fish-hd/hardware.h"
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
 if(strstr(v->key,"-rsp-plugin"))v->value="cxd4";
 if(strstr(v->key,"-cpucore"))v->value="dynamic_recompiler";
 if(strstr(v->key,"-angrylion-multithread"))v->value="1";
 if(strstr(v->key,"-43screensize"))v->value="1280x960";
 if(strstr(v->key,"-EnableNativeResFactor"))v->value="4";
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
   glReadPixels(0,0,1280,960,0x1908,0x1401,rgba);
   for(unsigned y=0;y<960;y++)for(unsigned x=0;x<1280;x++){
     unsigned a=((959-y)*1280+x)*4,b=(y*1280+x)*3;
     pixels[b]=rgba[a];pixels[b+1]=rgba[a+1];pixels[b+2]=rgba[a+2];
   }
   if(frame%100==0)fprintf(stderr,"VIDEO %u %u %u genuine hardware frame\n",frame,w,h);
 }
}
static size_t sound(const int16_t *d,size_t n){if(frame>=4600)fwrite(d,4,n,audio);return n;}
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
static void shot(void){char name[80];snprintf(name,sizeof(name),"frame-%u.ppm",frame);FILE *f=fopen(name,"wb");fprintf(f,"P6\n1280 960\n255\n");fwrite(pixels,1,sizeof pixels,f);fclose(f);}
int main(int argc,char **argv){
 retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();start_graphics();
 FILE *rom=fopen(argv[1],"rb");if(!rom)return 1;fseek(rom,0,SEEK_END);size_t n=ftell(rom);rewind(rom);void *data=malloc(n);fread(data,1,n,rom);fclose(rom);
 struct retro_game_info game={.path=argv[1],.data=data,.size=n};if(!retro_load_game(&game))return 2;
 if(hardware.context_reset)hardware.context_reset();
 retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
 struct retro_system_av_info av;retro_get_system_av_info(&av);fprintf(stderr,"AV %f %f\n",av.timing.fps,av.timing.sample_rate);
 retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);if(!ram)return 3;
 int enabled=argc>3&&atoi(argv[3])>=0;
 video=enabled?popen("ffmpeg -hide_banner -loglevel error -y -f rawvideo -pixel_format rgb24 -video_size 1280x960 -framerate 50 -i pipe:0 -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p -an record.mp4","w"):NULL;
 if(enabled&&video==NULL)return 5;
 audio=fopen("capture.raw","wb");
 unsigned save=0x1e6ef0, idle=0, prevMode=0;
 unsigned entered=0,under=0,won=0,swimSince=0,stage=0,returned=0,printedDry=0, revisited=0, finalReturn=0, dryChecked=0;
 int start=argc>4?strtol(argv[4],0,16):0x6e00;
 FILE*sf=fopen("/tmp/jokla/journey-final/end.state","rb");fseek(sf,0,SEEK_END);size_t sn=ftell(sf);rewind(sf);void*sd=malloc(sn);fread(sd,1,sn,sf);fclose(sf);if(!retro_unserialize(sd,sn))return 9;free(sd);
 for(frame=4600;frame<(argc>2?atoi(argv[2]):5550);frame++){
  unsigned p=frame>=330?play():0;
  if(frame==330&&p){
   FILE*seed=fopen("/tmp/jokla/seed.bin","rb");for(unsigned j=0;j<0x100c;j++)w8(save+j,fgetc(seed));fclose(seed);w32(save+0x1c,1);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0xf33,r8(save+0xf33)|4);w8(save+0xf17,r8(save+0xf17)|4);w8(save+0xf07,r8(save+0xf07)|0x20);
   w8(save+0x20,4);w8(save+5,0);w32(save+0x3ca0,0);w32(save+0x3ca8,0);w32(save+0x3cac,0);w32(save+0x3cb0,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,0x9000);
   w8(save+0xef8,r8(save+0xef8)|0x22);w8(save+0xef9,r8(save+0xef9)|0x89);w8(save+0xefa,r8(save+0xefa)|8);
   unsigned mode=atoi(argv[5]);w32(save+0x18,1);w16(save+0xc,mode==0?0x6000:mode==1?0x7000:mode==2?0x9000:mode==4?30037:mode==5?31858:mode==6?32722:0xf000);w8(save+0xf5b,mode==1?0x20:0);
   w16(p+0x1887a,start);w8(p+0x1887f,2);w8(p+0x18875,20);
   fprintf(stderr,"Triggered Cape entry %x from %x\n",start,p);
  }
  capture=argc>3 && atoi(argv[3])>=0 && frame>=(unsigned)atoi(argv[3]);
  buttons=0;stick_x=stick_y=0;
  if(p&&frame>540){
    unsigned q=r32(p+0x1ce4);for(;q;q=r32(q+0x12c))if(r16(q)==0x2b&&(r16(q+0x1c)&1)==0)break;
    if(q){
      unsigned player=r32(p+0x1ccc);float ax=rf(q+0x24),ay=rf(q+0x28),az=rf(q+0x2c);
      unsigned mode=atoi(argv[5]);float approach=mode==3?-70:mode>=4?-100:75;
      if(frame==600)save_state("entry.state");
      if(frame>=690&&frame<720){
        float px=ax+15,pz=az+approach;
        if(mode>=4){float yaw=(int16_t)r16(q+0xbe)*(float)(M_PI/32768.);px=ax-sinf(yaw)*85;pz=az-cosf(yaw)*85;}
        wf(player+0x24,px);wf(player+0x28,ay+2);wf(player+0x2c,pz);
        wf(player+0x108,px);wf(player+0x10c,ay+2);wf(player+0x110,pz);
        w16(player+0xbe,r16(q+0xbe));w16(player+0x32,r16(q+0xbe));
      }
      if(mode<4&&frame>=760&&frame<820&&frame%25<6)buttons=1;
      if(mode<4&&frame>=1000&&frame%180<6)buttons=1;
      if(mode>=4&&frame>=730){
       if(r16(p+0xa4)==0x61){
        toward(p,player,130,295,23000);
        float dx=rf(player+0x24)-130,dz=rf(player+0x2c)-295;
        if((r32(q+0x144)==1||dx*dx+dz*dz<625)&&frame%180<6)buttons=1;
       }else if(r16(save+0xc)>=32745&&r16(p+0xa4)==0x6c){
        toward(p,player,668,-845,23000);
        float dx=rf(player+0x24)-668,dz=rf(player+0x2c)+845;
        if(dx*dx+dz*dz<400&&frame%60<6)buttons=1;
       }else if(r32(q+0x13c)){
        float yaw=(int16_t)r16(q+0xbe)*(float)(M_PI/32768.);
        if(r16(p+0xa4)==0x6c&&ax<650&&az>150){}
        else if(az< -820)toward(p,player,668,-830,23000);
        else toward(p,player,ax-sinf(yaw)*85,az-cosf(yaw)*85,23000);
       }
      }
      if(frame%100==0)fprintf(stderr,"PAIR f=%u scene=%x draw=%x stage=%u script=%u mask=%u timer=%u flag=%x p=%.0f %.0f %.0f a=%.0f %.0f %.0f\n",frame,r16(p+0xa4),r32(q+0x13c),r32(q+0x144),r32(q+0x148),r32(q+0x154),r32(q+0x14c),r8(save+0xf5b),rf(player+0x24),rf(player+0x28),rf(player+0x2c),ax,ay,az);
    }
  }
  if(p&&frame%100==0)fprintf(stderr,"STATE mode=%u layer=%u cut=%x transition=%u cs=%u time=%x\n",r32(save+0x3ca8),r32(save+0x3cac),r32(save+8),r8(p+0x18875),r8(save+0x3f4c),r16(save+0xc));
  if(frame==650)save_state("ready.state");
  retro_run();if(capture){fwrite(pixels,1,sizeof pixels,video);if(frame%100==0)shot();}
 }
 save_state("end.state");if(video&&pclose(video)) return 8;
 fclose(audio);return 0;
}
