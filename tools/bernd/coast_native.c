#include "libretro.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
#include <math.h>
static uint8_t *ram;
static unsigned frame, buttons, fmt;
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
 if(!src||!w||!h)return;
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
static size_t sound(const int16_t *d,size_t n){if(frame>=600)fwrite(d,4,n,audio);return n;}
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
 for(frame=0;frame<(argc>2?atoi(argv[2]):5550);frame++){
  unsigned p=frame>=330?play():0;
  if(frame==330&&p){
   w8(save+0x20,4);w32(save+0x3ca8,0);w32(save+0x3cb0,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0xffef);w32(save+8,0);w16(save+0xc,0x9000);
   w8(save+0xef8,r8(save+0xef8)|0x20);w8(save+0xef9,r8(save+0xef9)|0x89);w8(save+0xefa,r8(save+0xefa)|8);
   unsigned mode=atoi(argv[5]);w32(save+0x18,mode/2+1);w16(save+0xc,mode%2?0xe000:0x8000);
   w16(p+0x1887a,start);w8(p+0x1887f,2);w8(p+0x18875,20);
   fprintf(stderr,"Triggered Cape entry %x from %x\n",start,p);
  }
  capture=argc>3 && atoi(argv[3])>=0 && frame>=(unsigned)atoi(argv[3]);
  buttons=0;stick_x=stick_y=0;
  if(p&&frame>540){
    unsigned mode=atoi(argv[5]),scenes[]={108,34,69,80,55,19};
    if(r16(p+0xa4)==scenes[mode]){
      if(mode==1&&argc>6&&atoi(argv[6])){
        w32(p+0x1e58,r32(p+0x1e58)|2);
        for(unsigned cat=0;cat<12;cat++)for(unsigned rock=r32(p+0x1ca0+20+12*cat);rock;rock=r32(rock+0x12c))if((r16(rock)&0xfff)==0x16d){w32(rock+0x138,0);w32(rock+0x13c,0);}
      }
      unsigned q=r32(p+0x1ce4);for(;q;q=r32(q+0x12c))if(r16(q)==0x29)break;
      if(q){
        unsigned player=r32(p+0x1ccc);float ax=rf(q+0x24),ay=rf(q+0x28),az=rf(q+0x2c);
        double facing=(int16_t)r16(q+0xbe)*M_PI/32768.;
        if(mode!=4&&frame>=690&&frame<720){
          wf(player+0x24,ax+sin(facing)*80);wf(player+0x28,ay+5);wf(player+0x2c,az+cos(facing)*80);
          wf(player+0x108,ax+sin(facing)*80);wf(player+0x10c,ay+5);wf(player+0x110,az+cos(facing)*80);
          w16(player+0xbe,r16(q+0xbe)+0x8000);w16(player+0x32,r16(q+0xbe)+0x8000);
        }
        if(frame>=755&&frame<820){toward(p,player,ax,az,12000);if(frame%25<6)buttons=1;}
        if(frame>=1000&&frame%180<6)buttons=1;

        if(frame>=820){
          unsigned cam=r32(p+0x800+4*r16(p+0x810)),view=p+0xb8;
          w16(cam+0x140,0);
          wf(view+0x28,ax+sin(facing+.65)*125);wf(view+0x2c,ay+45);wf(view+0x30,az+cos(facing+.65)*125);
          wf(view+0x34,ax);wf(view+0x38,ay+32);wf(view+0x3c,az);
          wf(view+0x40,0);wf(view+0x44,1);wf(view+0x48,0);wf(view+0x18,45);w32(view+0x160,r32(view+0x160)|5);
        }
        if(frame%100==0)fprintf(stderr,"BERND f=%u scene=%x draw=%x text=%x pos=%.0f %.0f %.0f player=%.0f %.0f %.0f day=%u time=%x\n",frame,r16(p+0xa4),r32(q+0x13c),r16(q+0x116),ax,ay,az,rf(player+0x24),rf(player+0x28),rf(player+0x2c),r32(save+0x18),r16(save+0xc));
      }
    }
  }
  retro_run();if(capture){fwrite(pixels,1,sizeof pixels,video);if(frame%25==0)shot();}
 }
 if(video&&pclose(video)) return 8;
 fclose(audio);return 0;
}
