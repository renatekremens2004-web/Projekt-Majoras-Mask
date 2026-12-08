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
int main(int argc,char **argv){
 if(argc<6){fprintf(stderr,"Usage: preview ROM FRAMES CAPTURE_START ENTRANCE_HEX MODE [STATE]\n");return 64;}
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
 unsigned save=0x1e6ef0, idle=0, prevMode=0, hadTalk=0, finishedAt=0;
 unsigned entered=0,under=0,won=0,swimSince=0,stage=0,returned=0,printedDry=0, revisited=0, finalReturn=0, dryChecked=0;
 int start=argc>4?strtol(argv[4],0,16):0x6e00;
 if(argc>6){FILE*f=fopen(argv[6],"rb");fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);void*b=malloc(n);fread(b,1,n,f);fclose(f);if(!retro_unserialize(b,n))return 9;free(b);unsigned mode=atoi(argv[5]);if(mode==4)w16(save+0xc,0xf555);if(mode==6)w16(save+0xc,39700);}
 for(frame=argc>6?650:0;frame<(argc>2?atoi(argv[2]):5550);frame++){
  unsigned p=frame>=330?play():0;
  if(frame==330&&p){
   FILE*seed=fopen(getenv("MM_PREVIEW_SEED")?getenv("MM_PREVIEW_SEED"):"seed.bin","rb");if(!seed){fprintf(stderr,"Set MM_PREVIEW_SEED to a valid local test save.\n");return 10;}for(unsigned j=0;j<0x100c;j++)w8(save+j,fgetc(seed));fclose(seed);w32(save+0x1c,1);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0xf33,r8(save+0xf33)|4);w8(save+0xf17,r8(save+0xf17)|4);w8(save+0xf07,r8(save+0xf07)|0x20);
   w8(save+0x20,4);w8(save+5,0);w32(save+0x3ca0,0);w32(save+0x3ca8,0);w32(save+0x3cac,0);w32(save+0x3cb0,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,0x9000);
   w8(save+0xef8,r8(save+0xef8)|0x22);w8(save+0xef9,r8(save+0xef9)|0x89);w8(save+0xefa,r8(save+0xefa)|8);
   unsigned mode=atoi(argv[5]);w32(save+0x18,3);w16(save+0xc,mode==4?0xf555:mode==1?0xe000:mode==3?0xb000:mode==5?38100:mode==6?39700:0x7000);w8(save+0xf5b,mode<2?0x20:0);
   w16(p+0x1887a,start);w8(p+0x1887f,2);w8(p+0x18875,20);
   fprintf(stderr,"Triggered Cape entry %x from %x\n",start,p);
  }
  capture=argc>3 && atoi(argv[3])>=0 && frame>=(unsigned)atoi(argv[3]);
  buttons=0;stick_x=stick_y=0;
  if(p&&frame>540){
    unsigned q=r32(p+0x1ce4);for(;q;q=r32(q+0x12c))if(r16(q)==0x2b&&(atoi(argv[5])==5?r16(q+0x1c)==22:atoi(argv[5])==6?(r16(q+0x1c)==24||r16(q+0x1c)==28)&&r32(q+0x13c):r16(q+0x1c)==(18+2*atoi(argv[5]))))break;
    if(q){
      unsigned player=r32(p+0x1ccc);float ax=rf(q+0x24),ay=rf(q+0x28),az=rf(q+0x2c);
      unsigned mode=atoi(argv[5]);float approach=mode==3?-70:mode>=4?-100:75;
      if(frame==600)save_state("entry.state");

      if(atoi(argv[5])<5&&atoi(argv[5])!=4&&frame>=760&&frame<820&&frame%25<6)buttons=1;
      if(atoi(argv[5])<5&&!finishedAt&&frame>=1000&&frame%180<6)buttons=1;


      if(atoi(argv[5])==4&&frame>=650&&!hadTalk&&hypotf(ax-rf(player+0x24),az-rf(player+0x2c))>25)toward(p,player,ax,az,32760);
      if(atoi(argv[5])==1&&frame>=1000&&!hadTalk)toward(p,player,ax+15,az+70,23000);
      unsigned other=r32(q+0x124), lead=r32(q+0x150);if(r32(q+0x144)==1||lead)hadTalk=1;
      if(hadTalk&&!r32(q+0x144)&&!lead&&!finishedAt)finishedAt=frame;
      if(atoi(argv[5])>=5&&frame>650){float yaw=(int16_t)r16(q+0xbe)*(float)(M_PI/32768.);toward(p,player,ax-sinf(yaw)*75,az-cosf(yaw)*75,32760);}
      if(frame%100==0)fprintf(stderr,"PAIR f=%u scene=%x draw=%x stage=%u script=%u mask=%u timer=%u flag=%x p=%.0f %.0f %.0f a=%.0f %.0f %.0f\n",frame,r16(p+0xa4),r32(q+0x13c),r32(q+0x144),r32(q+0x148),r32(q+0x154),r32(q+0x14c),r8(save+0xf5b),rf(player+0x24),rf(player+0x28),rf(player+0x2c),ax,ay,az);
    }
  }
  if(p&&atoi(argv[5])>=5&&frame>650){
   static unsigned point=0;static float inside[][3]={{60.0f,-480.0f,800.0f},{60.0f,-480.0f,440.0f},{60.0f,-480.0f,40.0f},{250.0f,-480.0f,-150.0f},{250.0f,-480.0f,-160.0f},{240.0f,-477.12f,-170.0f},{240.0f,-470.94f,-180.0f},{230.0f,-461.18f,-190.0f},{230.0f,-455.0f,-200.0f},{210.0f,-435.49f,-220.0f},{210.0f,-429.3f,-230.0f},{200.0f,-419.55f,-240.0f},{200.0f,-413.36f,-250.0f},{190.0f,-403.61f,-260.0f},{190.0f,-397.42f,-270.0f},{180.0f,-387.67f,-280.0f},{180.0f,-381.48f,-290.0f},{170.0f,-376.0f,-300.0f},{160.0f,-376.0f,-310.0f},{150.0f,-376.0f,-310.0f},{140.0f,-375.08f,-310.0f},{-20.0f,-272.36f,-310.0f},{-40.0f,-272.0f,-310.0f},{-50.0f,-272.0f,-300.0f},{-60.0f,-267.53f,-290.0f},{-90.0f,-241.49f,-260.0f},{-90.0f,-235.68f,-250.0f},{-100.0f,-226.97f,-240.0f},{-100.0f,-221.39f,-230.0f},{-110.0f,-212.68f,-220.0f},{-110.0f,-207.1f,-210.0f},{-120.0f,-198.39f,-200.0f},{-120.0f,-192.81f,-190.0f},{-130.0f,-184.1f,-180.0f},{-130.0f,-172.95f,-160.0f},{-140.0f,-168.0f,-150.0f},{-140.0f,-168.0f,-120.0f},{-130.0f,-163.66f,-110.0f},{-100.0f,-142.28f,-80.0f},{-100.0f,-132.98f,-60.0f},{-90.0f,-129.0f,-50.0f},{-90.0f,-129.0f,-40.0f},{-20.0f,-129.0f,30.0f},{140.0f,-129.0f,30.0f},{170.0f,-129.0f,0.0f},{170.0f,-129.0f,-10.0f},{190.0f,-129.0f,-30.0f},{190.0f,-129.0f,-40.0f},{200.0f,-129.0f,-50.0f},{200.0f,-129.0f,-60.0f},{220.0f,-129.0f,-80.0f},{220.0f,-129.0f,-90.0f},{270.0f,-129.0f,-140.0f},{270.0f,-129.0f,-160.0f},{250.0f,-129.0f,-180.0f},{240.0f,-114.0f,-190.0f},{220.0f,-114.0f,-190.0f},{210.0f,-99.0f,-190.0f},{190.0f,-99.0f,-190.0f},{180.0f,-84.0f,-200.0f},{160.0f,-84.0f,-230.0f},{100.0f,-84.0f,-260.0f},{-20.0f,-84.0f,-230.0f},{-25.0f,-84.0f,-180.0f}};static float town[][3]={{1000.0f,100.0f,-650.0f},{965.0f,100.0f,-810.0f},{918.0f,100.0f,-911.0f},{916.0f,132.0f,-1030.0f},{916.0f,169.0f,-1165.0f},{918.0f,200.0f,-1276.0f},{945.0f,200.0f,-1420.0f},{1043.0f,200.0f,-1537.0f},{1222.0f,200.0f,-1622.0f},{1330.0f,200.0f,-1730.0f},{1380.0f,200.0f,-1793.0f},{1480.0f,200.0f,-1793.0f},{1530.0f,175.0f,-1793.0f},{1600.0f,140.0f,-1793.0f},{1700.0f,90.0f,-1793.0f},{1960.0f,80.0f,-1793.0f}};float(*route)[3]=atoi(argv[5])==5?town:inside;unsigned count=atoi(argv[5])==5?sizeof(town)/sizeof(town[0]):sizeof(inside)/sizeof(inside[0]);unsigned pl=r32(p+0x1ccc);float dx=rf(pl+0x24)-route[point][0],dy=rf(pl+0x28)-route[point][1],dz=rf(pl+0x2c)-route[point][2];
   if(dx*dx+dz*dz<225&&fabsf(dy)<25&&point<count-1)point++;
   float progress[2]={0,0};unsigned pair=r32(p+0x1ce4);for(;pair;pair=r32(pair+0x12c))if(r16(pair)==0x2b&&(atoi(argv[5])==5?r16(pair+0x1c)==22:(r16(pair+0x1c)==24||r16(pair+0x1c)==28))&&r32(pair+0x13c))break;
   if(pair){unsigned who[2]={pl,pair};for(unsigned w=0;w<2;w++){float best=1e30f,cum=0;for(unsigned i=0;i<count-1;i++){float d[3],v[3],ll=0,dot=0;for(unsigned k=0;k<3;k++){d[k]=route[i+1][k]-route[i][k];v[k]=rf(who[w]+0x24+4*k)-route[i][k];ll+=d[k]*d[k];dot+=v[k]*d[k];}float t=fmaxf(0,fminf(1,dot/fmaxf(1,ll))),err=0;for(unsigned k=0;k<3;k++)err+=(v[k]-t*d[k])*(v[k]-t*d[k]);if(err<best){best=err;progress[w]=cum+t*sqrtf(ll);}cum+=sqrtf(ll);}}}
   if((pair&&progress[0]<progress[1]-65)||(!pair&&r16(save+0xc)>(atoi(argv[5])==5?39868:40067)))toward(p,pl,route[point][0],route[point][2],32760);else stick_x=stick_y=0;
   if(atoi(argv[5])==5&&r16(save+0xc)>39940&&!finishedAt)finishedAt=frame;
   if(atoi(argv[5])==6&&point==count-1&&fabsf(rf(pl+0x28)-route[count-1][1])<20&&hypotf(rf(pl+0x24)-route[count-1][0],rf(pl+0x2c)-route[count-1][2])<90&&!finishedAt)finishedAt=frame;
   if(frame%100==0)fprintf(stderr,"FOLLOW point=%u pos=%.0f %.0f %.0f\n",point,rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c));
  }
  if(p&&atoi(argv[5])==5&&frame>650&&r16(p+0xa4)!=0x6c){stick_x=stick_y=0;if(!finishedAt)finishedAt=frame;}
  if(p&&frame%100==0)fprintf(stderr,"STATE mode=%u layer=%u cut=%x transition=%u cs=%u time=%x\n",r32(save+0x3ca8),r32(save+0x3cac),r32(save+8),r8(p+0x18875),r8(save+0x3f4c),r16(save+0xc));
  if(frame==650)save_state("ready.state");
  if(finishedAt&&frame>finishedAt+150)break;
  retro_run();if(capture){fwrite(pixels,1,sizeof pixels,video);if(frame%100==0)shot();}
 }
 save_state("end.state");if(video&&pclose(video)) return 8;
 fclose(audio);return 0;
}
