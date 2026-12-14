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
 if(strstr(v->key,"-alt-map"))v->value="False";
 if(strstr(v->key,"-u-cbutton"))v->value="C4";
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
 static unsigned p=0x3de360;
 if(p&&r32(p+0x800)==(0x80000000u|(p+0x220)))return p;
 if(frame%15)return 0;
 for(p=0x200000;p<0x780000;p+=8)if(r32(p+0x800)==(0x80000000u|(p+0x220))&&r16(p+0xa4)<0x72)return p;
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

static unsigned min_free=0xffffffffu,min_largest=0xffffffffu,max_room,failed_frames,samples,max_nodes,node_capacity,water_frames,moving_vertices;
static void sample_memory(unsigned p) {
 unsigned cm=r16(p+0x830+0x44),cn=r16(p+0x830+0x46);node_capacity=cm;if(cn>max_nodes)max_nodes=cn;unsigned pl=r32(p+0x1ccc);if(n64_pointer(pl)&&rf(pl+0x8c)>0)water_frames++;if(cn>=cm){fprintf(stderr,"COLLISION NODE OVERFLOW %u/%u\n",cn,cm);exit(99);}
 unsigned a=0x1ec980, node=r32(a), previous=0,count=0,free_bytes=0,largest=0;
 if(r8(a+0x21)!=1)return;
 while(n64_pointer(node)&&r16(node)==0x7373&&count<1000&&r32(node+12)==previous){
  unsigned bytes=r32(node+4);
  if(r16(node+2)){free_bytes+=bytes;if(bytes>largest)largest=bytes;}
  previous=node;node=r32(node+8);count++;
 }
 if(node!=0||count<2)return;
 samples++;if(r8(a+0x20))failed_frames++;
 if(frame%100==0){unsigned ov=r32(0x800a5fe0+0x109b20+0x31*32+16);if(n64_pointer(ov)){unsigned info=ov+16+(int16_t)r16(ov+18),seg=r32(p+0x186ec),body=seg+(r32(info+244)&0xffffff),cur=r32(body+4)|0x80000000u,rest=seg+(r32(info)&0xffffff),n=r32(info+4),moved=0;if(n<20000&&n64_pointer(cur))for(unsigned j=0;j<n;j++)if(r32(cur+j*16)!=r32(rest+j*16))moved++;if(moved>moving_vertices)moving_vertices=moved;}}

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



 unsigned stage=0,at=0,save=0x1e6ef0,way=0,seen=0,pause=0,talked=0;
 const float route[][2]={{0,-560},{45,-620}};
 for(frame=0;frame<total;frame++){
  unsigned p=frame>120?play():0;buttons=0;stick_x=stick_y=right_x=right_y=0;
  unsigned scene=p?r16(p+0xa4):0xffff,pl=p?r32(p+0x1ccc):0;
  if(p&&stage==0&&frame>330){
   w32(save+0x1c,variant);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0x20,4);w8(save+0x21,0);w8(save+5,0);
   w8(save+0x99,0x34);w32(save+0x3ca0,0);w32(save+0x3ca4,0);w32(save+0x3ca8,0);w32(save+0x3cac,0);w32(save+0x3cb0,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,0x8000);w32(save+0x18,variant);w16(save+0x34,0x30);w16(save+0x36,0x30);w16(save+0x6c,1);w32(save+0xb8,2<<12);w16(save+0x3a,0);
   w16(p+0x1887a,0x1000);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;
  }

  if(frame%100==0)fprintf(stderr,"BOOT f=%u scene=%x stage=%u trans=%u\n",frame,scene,stage,p?r8(p+0x18875):255);
  if(frame==750){FILE*d=fopen("boot-ram.bin","wb");fwrite(ram,1,8388608,d);fclose(d);save_state("boot.state");}
  if(!p||!n64_pointer(pl)||r8(p+0x18875)!=0){run_frame();continue;}
  if(stage==1&&scene==1){stage=2;at=frame;if(record){video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50/3 -i pipe:0 -an -c:v libx264 -preset fast -crf 18 -threads 2 -pix_fmt yuv420p video.mp4","w");audio=fopen("audio.raw","wb");capture=1;}fprintf(stderr,"START f=%u day=%u\n",frame,r32(save+0x18));}
  if(stage==2&&scene==1){
   seen|=1u<<r8(p+0x186e0);sample_memory(p);
   if(pause){unsigned dt=frame-pause;if(dt<40)buttons=1<<12;if(r16(p+0x16810))talked=1;if(dt>60&&dt%180<6)buttons=1;if(talked&&dt>500&&!r16(p+0x16810)){pause=0;way=1;}}
   if(!pause&&frame>at+100&&way<sizeof(route)/sizeof(route[0])){
    float dx=route[way][0]-rf(pl+0x24),dz=route[way][1]-rf(pl+0x2c);
    if(dx*dx+dz*dz<18*18){if(way==0&&!talked&&variant==1)pause=frame;way++;fprintf(stderr,"WAY f=%u next=%u\n",frame,way);}
    else toward(p,pl,route[way][0],route[way][1],32767);
   }
   if(frame%100==0){char shot[64];sprintf(shot,"shot-%u.ppm",frame);FILE*q=fopen(shot,"wb");fprintf(q,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,q);fclose(q);for(int k=0;k<16;k++){unsigned q=r32(0x801fc910+0x38+k*4);if(n64_pointer(q)&&r8(q)&128)fprintf(stderr,"CH %d font=%u inst=%u\n",k,r8(q+7),r16(q+0x26));}fprintf(stderr,"F %u way=%u room=%u prev=%d x=%.1f y=%.1f z=%.1f music=%u\n",frame,way,r8(p+0x186e0),(int8_t)r8(p+0x186f4),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),r32(0x1d8ed0+86*16+4));fprintf(stderr," TEXT id=%x state=%u target=%x\n",r16(p+0x490c+0x11f04),r8(p+0x490c+0x11f22),r32(pl+0x730));
    unsigned wp=r32(pl+0x7c);fprintf(stderr," WALL ptr=%x flags=%x n=%d,%d,%d dist=%d\n",wp,r16(pl+0x90),(int16_t)r16(wp+8),(int16_t)r16(wp+10),(int16_t)r16(wp+12),(int16_t)r16(wp+14));unsigned a=r32(p+0x1cfc);for(int j=0;n64_pointer(a)&&j<70;j++,a=r32(a+0x12c))if(r16(a)==0x31){fprintf(stderr," A role=%u room=%d hint=%u seg=%x\n",r16(a+0x1c),(int8_t)r8(a+3),r8(a+0x11f),r32(a+0x13c));if(r16(a+0x1c)==14)fprintf(stderr," PYRO f=%u x=%.3f y=%.3f z=%.3f routeTick=%u yaw=%d\n",frame,rf(a+0x24),rf(a+0x28),rf(a+0x2c),r32(a+0x144),(int16_t)r16(a+0xbe));}
   }
  }
  if(stage==2&&way>=2&&frame<1490&&frame%150<4)buttons|=1<<12;
  if(stage==2&&scene==1&&frame>=1500&&frame<1510)buttons=(1<<13)|(1<<9);
  if(stage==2&&scene==1&&frame>=1540){
   unsigned target=r32(p+0x1cfc),cam=r32(p+0x800+4*r16(p+0x810));
   for(int j=0;n64_pointer(target)&&j<70;j++,target=r32(target+0x12c))if(r16(target)==0x31&&r16(target+0x1c)==14){
    float dx=rf(target+0x24)-rf(cam+0x5c),dy=rf(target+0x28)+35-rf(cam+0x60),dz=rf(target+0x2c)-rf(cam+0x64);
    float ax=rf(cam+0x50)-rf(cam+0x5c),ay=rf(cam+0x54)-rf(cam+0x60),az=rf(cam+0x58)-rf(cam+0x64);
    float ey=atan2f(dx,dz)-atan2f(ax,az),ep=atan2f(dy,sqrtf(dx*dx+dz*dz))-atan2f(ay,sqrtf(ax*ax+az*az));while(ey>M_PI)ey-=2*M_PI;while(ey<-M_PI)ey+=2*M_PI;
    static float lastY,lastP;static int sy=1,sp=1,prevX,prevY;
    if(frame%6==0){if(prevX&&fabsf(ey)>fabsf(lastY)+.008)sy=-sy;if(prevY&&fabsf(ep)>fabsf(lastP)+.008)sp=-sp;lastY=ey;lastP=ep;}
    stick_x=fabsf(ey)>.07?(ey>0?22000:-22000)*sy:0;stick_y=fabsf(ep)>.07?(ep>0?22000:-22000)*sp:0;prevX=stick_x;prevY=stick_y;
    if(frame%100==0)fprintf(stderr,"LOOK %u ey=%.3f ep=%.3f sx=%d sy=%d\n",frame,ey,ep,stick_x,stick_y);
    break;
   }
  }
  if(stage==2&&scene==0x37){stage=3;fprintf(stderr,"EXIT alias=%u\n",r32(0x1d8ed0+86*16+4));fprintf(stderr," TEXT id=%x state=%u target=%x\n",r16(p+0x490c+0x11f04),r8(p+0x490c+0x11f22),r32(pl+0x730));if(frame>at+200)break;}
  if(stage==3&&frame>at+140)break;
  run_frame();
 }
 if(video)pclose(video);if(audio)fclose(audio);
 FILE*report=fopen("proof.json","w");fprintf(report,"{\"day\":%u,\"roomsSeen\":%u,\"waypoints\":%u,\"minFree\":%u,\"failedFrames\":%u,\"stage\":%u,\"videoFrames\":%zu,\"minLargest\":%u,\"roomAllocation\":%u,\"collisionNodesUsed\":%u,\"collisionNodeCapacity\":%u,\"waterFrames\":%u,\"movingSkinVertices\":%u}",variant,seen,way,min_free,failed_frames,stage,video_frames,min_largest,max_room,max_nodes,node_capacity,water_frames,moving_vertices);fclose(report);
 fprintf(stderr,"RESULT day=%u rooms=%x way=%u min_free=%u failed=%u stage=%u\n",variant,seen,way,min_free,failed_frames,stage);
 retro_unload_game();retro_deinit();free(data);return seen==1&&!failed_frames?0:10;
}
