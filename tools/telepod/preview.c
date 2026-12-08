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
static const struct retro_core_option_v2_definition* defaults;
static unsigned char pixels[1280*960*3];
#include "native_hardware.h"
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
int main(int argc,char**argv){
 if(argc<9)return 64;
 retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();start_graphics();
 FILE*f=fopen(argv[1],"rb");fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);void*d=malloc(n);fread(d,1,n,f);fclose(f);struct retro_game_info game={.path=argv[1],.data=d,.size=n};if(!retro_load_game(&game))return 2;if(hardware.context_reset)hardware.context_reset();retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);if(!ram)return 3;
 int total=atoi(argv[2]),begin=atoi(argv[3]),entrance=strtol(argv[4],0,16),day=atoi(argv[5]),time=strtol(argv[6],0,16),form=atoi(argv[7]),reset=atoi(argv[8]);
 int talkDelay=getenv("MM_PREVIEW_TALK_DELAY")?atoi(getenv("MM_PREVIEW_TALK_DELAY")):900;
 video=begin>=0?popen("ffmpeg -hide_banner -loglevel error -y -f rawvideo -pixel_format rgb24 -video_size 1280x960 -framerate 50 -i pipe:0 -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p -an record.mp4","w"):NULL;audio=fopen("capture.raw","wb");unsigned save=0x1e6ef0,had=0,finished=0,setupDone=0,flags=argc>9?atoi(argv[9]):0;
 float way[512][3];unsigned wayCount=0,point=0;unsigned walkEnd=argc>11?strtoul(argv[11],0,10):0;int walking=argc>10; if(walking){FILE*w=fopen(argv[10],"r");if(!w)return 12;while(wayCount<512&&fscanf(w,"%f %f %f",&way[wayCount][0],&way[wayCount][1],&way[wayCount][2])==3)wayCount++;fclose(w);}
 for(frame=0;frame<total;frame++){
  unsigned p=frame>=330?play():0;
  if(!setupDone&&p){setupDone=1;FILE*seed=fopen(getenv("MM_PREVIEW_SEED"),"rb");if(!seed)return 10;for(unsigned j=0;j<0x100c;j++)w8(save+j,fgetc(seed));fclose(seed);w32(save+0x1c,1);w8(save+0x22,1);w16(save+0x2a,reset);w8(save+0x70,0);w8(save+0xf33,r8(save+0xf33)|4);w8(save+0xf17,r8(save+0xf17)|4);w8(save+0xf07,r8(save+0xf07)|0x20);
   w8(save+0x20,form);w8(save+5,0);w32(save+0x3ca0,0);w32(save+0x3ca8,0);w32(save+0x3cac,0);w32(save+0x3cb0,0);w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,time<0x4000||time>=0xc000);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,time);w32(save+0x18,day);
   w8(save+0xef8,r8(save+0xef8)|0x22);w8(save+0xef9,r8(save+0xef9)|0x89);w8(save+0xefa,r8(save+0xefa)|8);
   if(flags&1){w16(save+0x6c,(r16(save+0x6c)&0xfff0)|1);w8(save+0x88,0x3e);w8(save+0x89,0x39);w8(save+0x8a,0x32);w8(save+0x8b,0x33);w8(save+0x8c,0x34);}
   if(flags&2)w8(save+0xf00,r8(save+0xf00)|64);if(flags&4)w8(save+0x21,1);if(flags&8)w8(save+0xf06,r8(save+0xf06)|4);if(flags&32)w32(save+0x14,-3);
   w16(p+0x1887a,entrance);w8(p+0x1887f,2);w8(p+0x18875,20);fprintf(stderr,"ENTER %x\n",entrance);
  }
  buttons=0;stick_x=stick_y=right_x=0;capture=begin>=0&&frame>=(unsigned)begin;
  if(p&&frame>=600){
   unsigned q=r32(p+0x1cfc),count=0;for(;q;q=r32(q+0x12c))if(r16(q)==0x30&&r32(q+0x138)){count++;break;}
   unsigned pl=r32(p+0x1ccc);
   if(q){
    if(r32(q+0x144))had=1;if(had&&!r32(q+0x144)&&!finished)finished=frame;
    if(!getenv("MM_PREVIEW_ORBIT")&&!walking&&!had&&frame>=700){float yaw=(int16_t)r16(q+0xbe)*(float)(M_PI/32768.);float x=rf(q+0x24)-90,z=rf(q+0x2c)+30;if(hypotf(x-rf(pl+0x24),z-rf(pl+0x2c))>12)toward(p,pl,x,z,23000);}
    if(!getenv("MM_PREVIEW_ORBIT")&&!walking&&!had&&frame>=800)buttons|=1<<12;
    if(!getenv("MM_PREVIEW_ORBIT")&&!walking&&!finished&&frame>=(unsigned)talkDelay&&(frame-talkDelay)%180<6)buttons|=1;
    if(r32(q+0x144)==3){
     static float route[][2]={{-25,110},{-25,60},{5,110},{1,180}};
     if(!settledAt)settledAt=frame;
     if(frame>settledAt+90&&routePoint<4){
      if(hypotf(rf(pl+0x24)-route[routePoint][0],rf(pl+0x2c)-route[routePoint][1])<12)routePoint++;
      if(routePoint<4)toward(p,pl,route[routePoint][0],route[routePoint][1],20000);
     }
     buttons&=~1u;
    }
    if(walking&&frame>=650){while(point+1<wayCount&&hypotf(rf(pl+0x24)-way[point][0],rf(pl+0x2c)-way[point][2])<18&&fabsf(rf(pl+0x28)-way[point][1])<28)point++;float progress[2]={0,0};unsigned who[2]={pl,q};for(unsigned w=0;w<2;w++){float best=1e30f,cum=0;for(unsigned j=0;j+1<wayCount;j++){float v[3],delta[3],ll=0,dot=0;for(unsigned k=0;k<3;k++){delta[k]=way[j+1][k]-way[j][k];v[k]=rf(who[w]+0x24+4*k)-way[j][k];ll+=delta[k]*delta[k];dot+=v[k]*delta[k];}float alpha=fmaxf(0,fminf(1,dot/fmaxf(1,ll))),error=0;for(unsigned k=0;k<3;k++)error+=(v[k]-delta[k]*alpha)*(v[k]-delta[k]*alpha);if(error<best){best=error;progress[w]=cum+alpha*sqrtf(ll);}cum+=sqrtf(ll);}}if(progress[0]<progress[1]-65)toward(p,pl,way[point][0],way[point][2],32760);buttons|=1<<12;if(point==wayCount-1&&hypotf(rf(pl+0x24)-way[point][0],rf(pl+0x2c)-way[point][2])<35&&!finished)finished=frame;}
    if(frame%100==0)fprintf(stderr,"TELEPOD f=%u sc=%x room=%d stage=%u script=%u variant=%u draw=%x pos=%.1f %.1f %.1f yaw=%x pl=%.1f %.1f %.1f time=%x\n",frame,r16(p+0xa4),(int8_t)r8(p+0x186e0),r32(q+0x144),r32(q+0x148),r32(q+0x14c),r32(q+0x13c),rf(q+0x24),rf(q+0x28),rf(q+0x2c),r16(q+0xbe),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),r16(save+0xc));
   }else if(frame%100==0)fprintf(stderr,"NO DOCTOR f=%u sc=%x room=%d frames=%u p=%.0f %.0f %.0f time=%x cut=%x transition=%u\n",frame,r16(p+0xa4),(int8_t)r8(p+0x186e0),r32(p+0x18840),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),r16(save+0xc),r32(save+8),r8(p+0x18875));
  }
  if(p&&frame>=700&&getenv("MM_PREVIEW_ORBIT")){
   static unsigned point=0;static float route[][2]={{3780,1450},{3800,1620},{3780,1730},{3670,1730},{3630,1650}};
   unsigned pl=r32(p+0x1ccc);
   if(point<5){if(hypotf(rf(pl+0x24)-route[point][0],rf(pl+0x2c)-route[point][1])<12)point++;
    if(point<5)toward(p,pl,route[point][0],route[point][1],23000);else if(!finished)finished=frame;}
  }
  if(walking&&p&&frame>650&&walkEnd){unsigned now=r16(save+0xc);if(now<0x4000)now+=0x10000;if(now>=walkEnd&&!finished)finished=frame;}
  if(frame==650&&(flags&32))w32(save+0x14,flags&16?-2:0);
  if(p&&getenv("MM_TELEPOD_REENTER")&&frame==2200){w16(p+0x1887a,entrance);w8(p+0x1887f,2);w8(p+0x18875,20);fprintf(stderr,"REENTER requested with switch %08x\n",r32(p+0x1e5c));}
  if(p&&getenv("MM_TELEPOD_REENTER")&&frame==2800){unsigned q=r32(p+0x1cfc);for(;q;q=r32(q+0x12c))if(r16(q)==0x30)break;if(!q||r32(q+0x144)!=3||!(r32(p+0x1e5c)&0x80000000u))return 21;fprintf(stderr,"PASS native reentry retains opened pod and settled body\n");}
  retro_run();if(capture){fwrite(pixels,1,sizeof pixels,video);if(frame%300==0)shot();}if(frame==650)save_state("ready.state");if(finished&&frame>finished+100)break;
 }
 save_state("end.state");if(video&&pclose(video))return 8;fclose(audio);return 0;
}
