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
 if(getenv("QA_MUTE_OWL")) {unsigned sp=0x801fca70;if((r8(sp)&0x80)&&r8(sp+4)==0x45){wf(sp+0x2c,0);w8(sp,r8(sp)|4);}}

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
 if(argc<4)return 64;unsigned room=atoi(argv[2]),scene=strtoul(argv[3],0,16),entrance=argc>4?strtoul(argv[4],0,16):0x8c00;
 retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();start_graphics();FILE*f=fopen(argv[1],"rb");fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);void*data=malloc(n);fread(data,1,n,f);fclose(f);struct retro_game_info game={.path=argv[1],.data=data,.size=n};if(!retro_load_game(&game))return 2;if(hardware.context_reset)hardware.context_reset();retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);struct retro_system_av_info av;retro_get_system_av_info(&av);fprintf(stderr,"CAPTURE fps=%.9f sampleRate=%.9f\n",av.timing.fps,av.timing.sample_rate);
 unsigned noAt=0,noDone=0,afterNo=0,questSet=0;
 unsigned stage=0,at=0,save=0x1e6ef0,pat=0,hit=0,repeated=0,stageFrame=0;
 for(frame=0;frame<(argc>8?atoi(argv[8]):3400);frame++){
  unsigned p=frame>120?play():0,pl=p?r32(p+0x1ccc):0;buttons=0;stick_x=stick_y=right_x=right_y=0; if(frame%500==0)fprintf(stderr,"BOOT f=%u p=%x scene=%x room=%u stage=%u\n",frame,p,p?r16(p+0xa4):255,p?r8(p+0x186e0):255,stage);
  if(p&&stage==0&&frame>330){
   w32(save+0x1c,1);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0x20,argc>9?atoi(argv[9]):2);w8(save+0x21,0);w8(save+5,0);
   for(int j=0;j<5;j++)w32(save+0x3ca0+j*4,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,argc>12?strtoul(argv[12],0,16):0x8000);if(argc>12){unsigned tod=strtoul(argv[12],0,16);w32(save+0x10,tod<0x4000||tod>=0xc000);}w32(save+0x18,1);w8(save+0x38,1);w8(save+0x39,0);w8(save+0x40,1);w8(save+0x71,1);if(argc>11&&atoi(argv[11]))w8(save+0x73,3);w8(save+0xa1,0);w16(save+0x34,0x100);w16(save+0x36,0xe0);w16(save+0x6c,1);w32(save+0xb8,2<<12);w8(save+0xefa,0xc0);w8(save+0xefb,7);if(scene==0x38)w8(save+0xf2f,128);
   w16(p+0x1887a,entrance);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;stageFrame=frame;
  }
  if(p&&n64_pointer(pl)&&stage==1&&r16(p+0xa4)==scene&&r8(p+0x186e0)==room&&frame>stageFrame+(scene==0x38||scene==0x13?120:800)){
    if(argc>7&&scene!=0x38)for(int k=0;k<3;k++){unsigned off=k==0?0x24:k==1?8:0x108;wf(pl+off,atof(argv[5]));wf(pl+off+4,atof(argv[6]));wf(pl+off+8,atof(argv[7]));} if(repeated)for(int k=0;k<3;k++){unsigned off=k==0?0x24:k==1?8:0x108;wf(pl+off,-600);wf(pl+off+4,105);wf(pl+off+8,0);} if(room==7){w16(pl+0x32,32768);w16(pl+0xbe,32768);} at=frame;stage=2;capture=1;video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50/3 -i pipe:0 -an -c:v libx264 -preset fast -crf 20 -threads 2 -pix_fmt yuv420p native.mp4","w");audio=fopen("audio.raw","wb");
  }
  if(p&&stage==2){
   unsigned dt=frame-at;
   if(argc>11&&atoi(argv[11])&&room==7){w8(save+0xf5a,r8(save+0xf5a)|1);w32(p+0x1e68,r32(p+0x1e68)|(1u<<27));}
   if(room==5){for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x65){
    if(dt%100==0)fprintf(stderr,"GEKKO f=%u state=%u scale=%.3f action=%x draw=%x AC=%x\n",frame,r8(q+0x2b0),rf(q+0x5c),r32(q+0x188),r32(q+0x13c),r8(q+0x63d));
    if(!hit&&dt>200&&(r8(q+0x63d)&1)&&r16(p+0x810)==0){w32(q+0x634,pl);w32(q+0x668,q+0x644);w32(q+0x660,q+0x62c);w8(q+0xb8,1);w8(q+0xb9,0);w8(q+0x63d,r8(q+0x63d)|2);hit=1;fprintf(stderr,"FIXTURE native hit delivered\n");}
   }}

   if(room==7){w32(p+0x1e70,r32(p+0x1e70)|128);if(!(r8(save+0xf5a)&1)){w16(pl+0x32,32768);w16(pl+0xbe,32768);toward(p,pl,-1830,-2155,22000);if(dt%75<6)buttons=1;}}

   if(dt==100||dt==500||dt==1000||dt==1500||dt==1800||dt==2200){save_state("start.state");char shot[64];sprintf(shot,"shot-%u.ppm",dt);FILE*q=fopen(shot,"wb");fprintf(q,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,q);fclose(q);}
   for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x52&&r16(q+0x1c)<5)pat=q;
   if(pat&&r32(pat+0x1b0)==0&&dt>120&&(room!=7||r8(save+0xf5a)&1)&&(dt<600||room==7)){float distance=hypotf(rf(pl+0x24)-rf(pat+0x24),rf(pl+0x2c)-rf(pat+0x2c));unsigned role=r16(pat+0x1c);if(distance>(role==1?165:95))toward(p,pl,rf(pat+0x24),rf(pat+0x2c),32760);if(distance<(role==1?205:130))buttons=dt%75<6?1:0;}
   if(getenv("QA_WALK_AFTER"))for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x52&&r16(q+0x1c)==8&&r32(q+0x1b0)==9){stick_y=20000;}
   if(scene==0x5f&&pat&&r32(pat+0x1b0)==9&&rf(pl+0x28)>2300)toward(p,pl,0,0,32760);
   if(dt>260&&dt%100<6)buttons=1;
   if(getenv("QA_NO_ONCE")){
    if(!noDone&&r16(p+0x16810)==0x2f99&&r8(p+0x1682e)==66){w8(p+0x1692d,1);buttons=1;noDone=1;fprintf(stderr,"QA selected Nein flags=%x mode=%u endType=%u\n",r8(save+0xf5a),r8(p+0x1682e),r8(p+0x1692c));}
    if(noDone&&!afterNo&&r16(p+0x16810)==0x2f98){afterNo=1;fprintf(stderr,"QA replayed full body flags=%x\n",r8(save+0xf5a));}
   }
   if(getenv("QA_POST_SONG")&&!questSet&&dt>1800&&r16(p+0x16810)==0){w32(save+0xbc,r32(save+0xbc)|0x8000);questSet=1;fprintf(stderr,"QA acquired Song of Soaring at dt=%u\n",dt);}

   if(argc>10&&atoi(argv[10])&&!repeated&&room==8&&pat&&r32(pat+0x1b0)==9&&dt>1350){fprintf(stderr,"QA transition to second Patrick encounter\n");w16(p+0x1887a,0x8c10);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;stageFrame=frame;room=0;repeated=1;pat=0;}
   if(dt%100==0){fprintf(stderr,"STATE f=%u room=%u pos=%.1f,%.1f,%.1f msg=%x mode=%x camera=%u flags=%x/%x pat=%x state=%u gameFrames=%u\n",frame,r8(p+0x186e0),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),r16(p+0x16810),r8(p+0x1682e),r16(p+0x810),r8(save+0xf59),r8(save+0xf5a),pat,pat?r32(pat+0x1b0):0,r32(p+0x18840));fprintf(stderr,"AUDIO seq=%x font99=%x inventoryIce=%x fanfare=%x\n",r8(0x801fc914),r16(0x800a5fe0+0x132cd0+198),r8(save+0x73),r8(0x801fca74));sample_memory(p);
    for(int si=0;si<5;si++){unsigned sp=0x801fc910+si*0x160;fprintf(stderr,"PLAYER %u flags=%x id=%x font=%u fade=%.5f volume=%.5f scale=%.5f applied=%.5f\n",si,r8(sp),r8(sp+4),r8(sp+5),rf(sp+0x1c),rf(sp+0x24),rf(sp+0x2c),rf(sp+0x30));
     if(si==1)for(int ci=0;ci<16;ci++){unsigned c=r32(sp+0x38+ci*4);if(n64_pointer(c))fprintf(stderr,"CH %u flags=%x font=%u inst=%u volume=%.5f applied=%.5f ptr=%x L0=%x\n",ci,r8(c),r8(c+7),r16(c+0x26),rf(c+0x30),rf(c+0x38),r32(c+0x4c),r32(c+0x54));}}
    if(dt==1000){FILE*f=fopen("during.bin","wb");fwrite(ram,1,0x800000,f);fclose(f);}
fprintf(stderr,"CHOICE idx=%u endType=%u mode=%u\n",r8(p+0x1692d),r8(p+0x1692c),r8(p+0x1682e));
    for(int cat=0;cat<12;cat++)for(unsigned q=r32(p+0x1cb4+cat*12);n64_pointer(q);q=r32(q+0x12c))if(r16(q)==0x52&&r16(q+0x1c)>=5&&r16(q+0x1c)<10){unsigned st=q+0x1b0,o=r32(st+136);fprintf(stderr,"OWL f=%u role=%u phase=%u timer=%u bird=%x xyz=%.1f,%.1f,%.1f yaw=%d pitch=%d roll=%d oldBgm=%x delay=%u hud=%u wait=%u fanfareActive=%x\n",frame,r16(q+0x1c),r32(st),r32(st+24),o,o?rf(o+0x24):0,o?rf(o+0x28):0,o?rf(o+0x2c):0,o?(int16_t)r16(o+0xbe):0,o?(int16_t)r16(o+0xbc):0,o?(int16_t)r16(o+0xc0):0,r32(st+112),r32(st+116),r16(save+0x3f22),r32(st+20),r8(0x801fca70)&128);}
   }
  }
  if(getenv("QA_HOLD_OWL")&&stage==2&&frame-at<1800&&r8(0x801fca74)==0x45)buttons=0;
  run_frame();
 }
 fprintf(stderr,"CAPTURE videoFrames=%zu audioFrames=%zu\n",video_frames,audio_frames);fprintf(stderr,"MEMORY samples=%u minFree=%u minLargest=%u arenaFailures=%u objectOverflowFrames=%u maxObjectsBytes=%u objectCapacity=%u\n",samples,min_free,min_largest,failed_frames,objectOverflowFrames,objectMaxUsed,objectCapacity);if(video)pclose(video);if(audio)fclose(audio);FILE*dump=fopen("ram.bin","wb");fwrite(ram,1,0x800000,dump);fclose(dump);retro_unload_game();retro_deinit();return capture&&samples>=3?0:70;
}
