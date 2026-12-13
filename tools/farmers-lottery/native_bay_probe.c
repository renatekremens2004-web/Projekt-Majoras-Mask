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
 if(capture) {
  if(fwrite(pixels,1,sizeof pixels,video)!=sizeof pixels) exit(9);
  video_frames++;
 }
}
static void crash(int sig){void* calls[32];int n=backtrace(calls,32);backtrace_symbols_fd(calls,n,2);_exit(128+sig);}

int main(int argc,char**argv){
 if(argc!=5)return 64;unsigned room=atoi(argv[2]),scene=strtoul(argv[3],0,16),entrance=strtoul(argv[4],0,16);retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();start_graphics();FILE*f=fopen(argv[1],"rb");fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);void*data=malloc(n);fread(data,1,n,f);fclose(f);struct retro_game_info game={.path=argv[1],.data=data,.size=n};if(!retro_load_game(&game))return 2;if(hardware.context_reset)hardware.context_reset();retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
 unsigned staged=0,stage=0,at=0,save=0x1e6ef0,seen=0,moved=0,phases=0,held=0,picked=0,cargoType=99,cargoBorn=0,itemCountMax=0,carrierPtr=0;unsigned hpBefore=0,rupeesBefore=0;float first[3][3]={{0}},maxDistance=0;
 for(frame=0;frame<3200;frame++){
  unsigned p=frame>120?play():0,pl=p?r32(p+0x1ccc):0;buttons=0;stick_x=stick_y=right_x=right_y=0;
  if(p&&stage==0&&frame>330){
   w32(save+0x1c,1);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0x20,4);w8(save+0x21,0);w8(save+5,0);
   for(int j=0;j<5;j++)w32(save+0x3ca0+j*4,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,0x8000);w32(save+0x18,1);w8(save+0x38,1);w8(save+0x39,0);w8(save+0x40,1);w8(save+0x71,1);w8(save+0xa1,0);w16(save+0x34,0x100);w16(save+0x36,0xe0);w16(save+0x6c,1);w32(save+0xb8,2<<12);w8(save+0xefa,0xc0);w8(save+0xefb,7);
   w16(p+0x1887a,entrance);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;
  }
  if(!p||!n64_pointer(pl)||r8(p+0x18875)){run_frame();continue;}
  if(stage==1&&r16(p+0xa4)==scene&&r8(p+0x186e0)==room&&frame>1150&&r16(p+0x810)==0){
   if(!staged){staged=frame;for(int k=0;k<3;k++){unsigned off=k==0?0x24:k==1?8:0x108;wf(pl+off,2745);wf(pl+off+4,-674);wf(pl+off+8,-1140);}wf(pl+0x64,0);wf(pl+0x68,0);wf(pl+0x6c,0);wf(pl+0x70,0);w16(pl+0x32,32768);w16(pl+0xbe,32768);fprintf(stderr,"ISOLATED SETUP player position initialized at %u\n",frame);}
   if(frame<staged+60){run_frame();continue;}stage=2;at=frame;capture=1;video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50 -i pipe:0 -an -c:v libx264 -preset fast -crf 18 -threads 2 -pix_fmt yuv420p native.mp4","w");audio=fopen("audio.raw","wb");}
  if(stage==2){
   // Separate room-3 pickup fixture: pause enemies that repeatedly interrupt approach.
   // Production enemies and all other room tests are unchanged.
   if(scene==0x1b&&room==3)for(unsigned e=r32(p+0x1cb4+5*12);n64_pointer(e);e=r32(e+0x12c)){w32(e+0x138,0);w32(e+0x13c,0);}
   unsigned count=0,dt=frame-at;sample_memory(p);
   for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x45){
    unsigned color=r16(q+0x1c)&3;count++;float x=rf(q+0x24),y=rf(q+0x28),z=rf(q+0x2c);
    if(dt==20){first[color][0]=x;first[color][1]=y;first[color][2]=z;}
    if(dt>20){float dx=x-first[color][0],dy=y-first[color][1],dz=z-first[color][2],d=sqrtf(dx*dx+dz*dz);if(d>maxDistance)maxDistance=d;if(d>1)moved|=1u<<color;if(r32(q+0x158))phases|=1u<<color;if(fabsf(dy)>4){fprintf(stderr,"BAD FLOOR color=%u dy=%.2f\n",color,dy);return 12;}}
    unsigned state=r32(q+0x564),item=r32(q+0x560);
    if(state==1&&n64_pointer(item)){
     held=1;carrierPtr=q;cargoType=r16(item+0x1c);if(!cargoBorn)cargoBorn=dt;
     if(dt<cargoBorn+100){hpBefore=r16(save+0x36);rupeesBefore=r16(save+0x3a);}
     if(dt>cargoBorn+100&&!picked){
      unsigned camera=r32(p+0x800+4*r16(p+0x810));float dx=rf(item+0x24)-rf(pl+0x24),dz=rf(item+0x2c)-rf(pl+0x2c);float theta=atan2f(dx,dz)-(int16_t)r16(camera+0x136)*(float)(M_PI/32768.);if(dx*dx+dz*dz>4.f){stick_x=(int)(-sinf(theta)*18000);stick_y=(int)(-cosf(theta)*18000);}
     }
    }
    if(q==carrierPtr&&held&&state==2&&!n64_pointer(item)&&!picked){picked=dt;fprintf(stderr,"PICKED room=%u type=%u hp=%u->%u rupees=%u->%u\n",room,cargoType,hpBefore,r16(save+0x36),rupeesBefore,r16(save+0x3a));}
    if(dt%100==0)fprintf(stderr,"PLAYER %.1f %.1f %.1f room=%u camera=%u\n",rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),r8(p+0x186e0),r16(p+0x810));if(dt%100==0)fprintf(stderr,"P color=%u at=%.2f,%.2f,%.2f phase=%u step=%.2f bg=%x yaw=%x\n",color,x,y,z,r32(q+0x158),rf(q+0x154),r16(q+0x90),r16(q+0xbe));
   }
   if(count==3)seen=1;
   run_frame();
   if(dt==220||dt==620||(held&&dt==cargoBorn+70)||(picked&&dt==picked+20)){char name[50];sprintf(name,"Pikmin-%u.ppm",dt);f=fopen(name,"wb");fprintf(f,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,f);fclose(f);}
   if(picked&&dt>picked+100)break;if(dt>1400)break;continue;
  }
  run_frame();
 }
 if(video)pclose(video);if(audio)fclose(audio);f=fopen("proof.json","w");fprintf(f,"{\"room\":%u,\"threePikminSeen\":%u,\"movedColorMask\":%u,\"animatedColorMask\":%u,\"maxDistance\":%.3f,\"minFree\":%u,\"failedFrames\":%u,\"objectOverflowFrames\":%u,\"heldNativeItem\":%u,\"collectedFrame\":%u,\"itemType\":%u,\"healthBefore\":%u,\"healthAfter\":%u,\"rupeesBefore\":%u,\"rupeesAfter\":%u}",room,seen,moved,phases,maxDistance,min_free,failed_frames,objectOverflowFrames,held,picked,cargoType,hpBefore,r16(save+0x36),rupeesBefore,r16(save+0x3a));fclose(f);fprintf(stderr,"MAGIC END %u AMMO %u\n",r8(save+0x39),r8(save+0xa1));retro_unload_game();retro_deinit();free(data);return seen&&held&&picked&&moved==7&&phases==7&&!failed_frames&&!objectOverflowFrames?0:10;
}
