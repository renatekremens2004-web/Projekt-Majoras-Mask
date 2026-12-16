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
static unsigned settledAt, routePoint, began, ended;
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
 if(!src||!w||!h||!capture||!video||frame%3)return;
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
  if(id==0x20ed||id==0x2036||id==0x2837||id==0x28e1||id==0x28a7||id==0x28d5||id==0x3878||id==0x3885) {
   unsigned gain=r32(e+0x10),pitch=r32(e+0x0c);
   if(n64_pointer(gain)&&n64_pointer(pitch))
    fprintf(stderr,"SFX f=%u id=%04x gain=%.3f pitch=%.3f\n",frame,id,rf(gain),rf(pitch));
  }
 }
 if(capture&&video&&frame%3==0) {
  if(fwrite(pixels,1,sizeof pixels,video)!=sizeof pixels) exit(9);
  video_frames++;
 }
}
static void crash(int sig){void* calls[32];int n=backtrace(calls,32);backtrace_symbols_fd(calls,n,2);_exit(128+sig);}
static unsigned qa_u32(FILE *f){unsigned char b[4];if(fread(b,1,4,f)!=4)exit(65);return (unsigned)b[0]|(unsigned)b[1]<<8|(unsigned)b[2]<<16|(unsigned)b[3]<<24;}
static void qa_apply(void *data,size_t n,const char *path){FILE*f=fopen(path,"rb");char magic[4];if(!f||fread(magic,1,4,f)!=4||memcmp(magic,"MMQA",4))exit(66);unsigned count=qa_u32(f);if(count>100000)exit(67);for(unsigned i=0;i<count;i++){unsigned off=qa_u32(f),bytes=qa_u32(f);if((unsigned long long)off+bytes>n||fread((unsigned char*)data+off,1,bytes,f)!=bytes)exit(68);}if(fgetc(f)!=EOF)exit(69);fclose(f);fprintf(stderr,"PRIVATE MEMORY START: %u bounded regions; source ROM untouched\n",count);}
int main(int argc,char **argv){
 signal(SIGSEGV,crash);
 if(argc<5||argc>6)return 64;
 const unsigned variant=atoi(argv[2]), record=atoi(argv[3]), total=atoi(argv[4]);
 retro_set_environment(env);retro_set_video_refresh(vid);retro_set_audio_sample(samp);
 retro_set_audio_sample_batch(sound);retro_set_input_poll(poll);retro_set_input_state(input);
 retro_init();start_graphics();
 FILE *file=fopen(argv[1],"rb");if(!file)return 2;
 fseek(file,0,SEEK_END);size_t n=ftell(file);rewind(file);
 void *data=malloc(n);if(fread(data,1,n,file)!=n)return 3;fclose(file);
 if(argc==6)qa_apply(data,n,argv[5]);
 struct retro_game_info game={.path=argv[1],.data=data,.size=n};
 if(!retro_load_game(&game))return 4;
 if(hardware.context_reset)hardware.context_reset();
 retro_set_controller_port_device(0,RETRO_DEVICE_JOYPAD);
 retro_run();ram=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
 fprintf(stderr,"SYSTEM RAM %zu\n",retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM));
 if(!ram||retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)!=8388608)return 5;





 unsigned broodStart=0,broodEnd=0,firstYoung=0,secondYoung=0,emerged=0,alivePeak=0,squashed=0,contacts=0;
 unsigned attacks=0,guards=0,dodges=0,lastDodge=0,lastSwing=0,pursuits=0,prevPhase=0,prevMode=0;
 unsigned oldPhase=99,guardedTicks=0,audioStart=0,flames=0,lastModel=0,stopped=0;
 unsigned stage=0,at=0,save=0x1e6ef0,npc=0,began=0,dead=0,playerHit=0,hits=0,oldhp=60,reentry=0,collectedAt=0,shotAt=0;unsigned hpStart=0x100;
 unsigned baseSeq=0,baseFont=0,reloaded=0;
 for(frame=0;frame<total;frame++){
  unsigned p=frame>120?play():0;buttons=0;stick_x=stick_y=right_x=right_y=0;unsigned scene=p?r16(p+0xa4):0xffff,pl=p?r32(p+0x1ccc):0;
  if(p&&stage==0&&frame>330){
   w32(save+0x1c,1);w8(save+0x22,1);w16(save+0x2a,1);w8(save+0x70,0);w8(save+0x20,4);w8(save+0x21,0);w8(save+5,0);
   w8(save+0x71,1);w32(save+0xb8,r32(save+0xb8)|3);w8(save+0xa1,50);w8(save+0x4d,1);w8(save+0x5d,1);w8(save+0x99,0x34);
   w32(save+0x3ca0,0);w32(save+0x3ca4,0);w32(save+0x3ca8,0);w32(save+0x3cac,0);w32(save+0x3cb0,0);
   w8(save+0x3f42,2);w16(save+0x3f4a,0);w16(save+0x3f4e,0xffff);w32(save+0x14,0);w32(save+0x10,0);w8(save+0x3f4c,0);w32(save+8,0);w16(save+0xc,0x8000);w32(save+0x18,1);w8(save+0x38,1);w8(save+0x42,1);w8(save+0xd3,20);w16(save+0x34,hpStart);w16(save+0x36,hpStart);w16(save+0x6c,0x11);w16(save+0x3a,0);w8(save+0xf5b,(r8(save+0xf5b)&0xf0)|((variant==1||variant==7)?8:7));
   w16(p+0x1887a,0x1000);w8(p+0x1887f,2);w8(p+0x18875,20);stage=1;
  }
  if(frame%100==0)fprintf(stderr,"BOOT f=%u scene=%x stage=%u trans=%u\n",frame,scene,stage,p?r8(p+0x18875):255);
  if(!p||!n64_pointer(pl)||r8(p+0x18875)!=0){run_frame();continue;}
  npc=0;for(unsigned q=r32(p+0x1cf0),j=0;n64_pointer(q)&&j<100;j++,q=r32(q+0x12c))if(r16(q)==0x56){npc=q;break;}
  if(stage==1&&scene==0x2d&&npc){stage=2;at=frame;if(record){if(record==1)video=popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50/3 -i pipe:0 -an -c:v libx264 -preset fast -crf 18 -threads 2 -pix_fmt yuv420p video.mp4","w");audio=fopen("audio.raw","wb");capture=1;}}
  if(stage==2&&npc){if(!collectedAt&&r16(save+0x34)>hpStart)collectedAt=frame;
   sample_memory(p);unsigned phase=r32(npc+0x1a0),hp=r32(npc+0x1b0);
   if(variant==10){
    unsigned seq=r32(0x800a5fe0+0x132ef0+99*16),font=r16(0x800a5fe0+0x132cd0+99*2);
    unsigned born=r32(npc+0x228),live=r32(npc+0x22c),flags=r8(save+0xf5b)&15;
    if(frame==at){baseSeq=seq;baseFont=font;}
    if(!reentry&&phase==11&&r32(npc+0x1bc)>=160){
     fprintf(stderr,"INTERRUPT f=%u hp=%u born=%u live=%u flags=%x seq=%x font=%x\n",frame,hp,born,live,flags,seq,font);
     if(hp!=36||born!=24||!live||flags!=7||seq==baseSeq)return 34;
     reentry=frame;w16(p+0x1887a,0x1000);w8(p+0x1887f,2);w8(p+0x18875,20);
    }
    if(reentry){
     if(frame>reentry+500&&phase==1){
      fprintf(stderr,"RELOADED f=%u hp=%u born=%u live=%u flags=%x seq=%x font=%x\n",frame,hp,born,live,flags,seq,font);
      if(hp!=60||born||live||flags!=7||seq!=baseSeq||font!=baseFont||r32(npc+0x1c4)||r32(npc+0x224))return 35;
      reloaded=1;break;
     }
     run_frame();continue;
    }
   }
   if(hp<oldhp){hits++;oldhp=hp;fprintf(stderr,"NATIVE HIT f=%u hp=%u\n",frame,hp);}
   if(r16(save+0x36)<hpStart)playerHit++;
   if(phase==2&&!began){began=frame;fprintf(stderr,"AMBUSH BEGIN %u\n",frame);}
   if(phase==6&&!dead){dead=frame;fprintf(stderr,"DEFEATED %u flags=%x\n",frame,r8(save+0xf5b));}
   if(variant!=9&&variant!=10){
   if((phase==1&&frame%150<6)||phase==2)buttons=1<<12;
   if(frame>at+150&&phase==1)toward(p,pl,830,1780,23000);
   if((phase==7||phase==9)&&frame%60<8)buttons=1;
   if(phase==9){toward(p,pl,rf(npc+0x24),rf(npc+0x2c),22000);if(frame%60<8)buttons=1;}
   if(phase>=3&&phase<=5){buttons=1<<12;if(variant==0&&phase!=5)toward(p,pl,rf(npc+0x24),rf(npc+0x2c),24000);if(phase==5){buttons=frame%90<12?1<<12:0;toward(p,pl,rf(npc+0x24),rf(npc+0x2c),23000);}
   if(variant==5){float dx=rf(npc+0x24)-rf(pl+0x24),dz=rf(npc+0x2c)-rf(pl+0x2c),dd=dx*dx+dz*dz;if(phase!=5&&dd<330.f*330.f)stick_y=22000;if(began&&frame>began+350&&(!shotAt||frame>shotAt+95)&&((phase==3&&dd>300.f*300.f)||(phase==4&&!r32(npc+0x1b8)&&r32(npc+0x1bc)<12)||(phase==5&&r32(npc+0x1b8))))shotAt=frame;if(shotAt&&frame<shotAt+30)right_x=-32767;else if(phase!=5&&(!shotAt||frame>=shotAt+45))buttons|=1<<11;}else if(variant==3){if(frame<began+2200)buttons|=1<<11;else if(frame%120<12)right_x=-32767;}else if(began&&frame>began+400&&frame%75<6)buttons|=2;}
   }else{
    // After the private starting save is loaded this route sends pad input only.
    // Keep Z through the wind-up. Alternate lateral hops with guarding the bite.
    unsigned mode=r32(npc+0x1b8),tick=r32(npc+0x1bc),age=r32(npc+0x1ac);
    float dx=rf(npc+0x24)-rf(pl+0x24),dz=rf(npc+0x2c)-rf(pl+0x2c);
    float dist=sqrtf(dx*dx+dz*dz);
    enum {A=1,B=2,R=1<<11,Z=1<<12};
    buttons=0;stick_x=stick_y=0;
    if(phase==1){
     if(frame>at+150)toward(p,pl,830,1780,30500);
     if(frame<at+160&&frame%150<6)buttons=Z;
     if(frame>=at+594&&frame<at+615)buttons=Z;
    }
    if(phase==2)buttons=Z;
    if(phase>=3&&phase<=5){
     buttons=Z;
     if(phase==5&&prevPhase!=5)pursuits++;
     if(phase==4&&!mode&&(prevPhase!=4||prevMode))attacks++;
     if(phase==5){
      if(dist>240)buttons=0;
      toward(p,pl,rf(npc+0x24),rf(npc+0x2c),30000);
     }else{
      if(dist>100)toward(p,pl,rf(npc+0x24),rf(npc+0x2c),29500);
      int danger=phase==4&&((!mode&&tick>=16)||(mode&&tick<=10));
      if(danger&&attacks%3==2&&dist<225&&!mode&&tick>=20&&frame>lastDodge+90){
       lastDodge=frame;dodges++;fprintf(stderr,"DODGE %u d=%.1f\n",frame,dist);
      }
      if(lastDodge&&frame<lastDodge+21){
       stick_x=dodges&1?30700:-30700;stick_y=0;
       if(frame<lastDodge+6)buttons|=A;
      }else if(danger&&attacks%3!=2&&dist<254){
       stick_x=stick_y=0;buttons|=R;guards++;
      }
     }
     int window=phase==3||phase==5||(phase==4&&((!mode&&tick<10)||(mode&&tick>=11)));
     if(window&&dist<155&&frame>lastSwing+44&&!(buttons&(A|R))&&frame>lastDodge+30)lastSwing=frame;
     if(lastSwing&&frame<lastSwing+6)buttons|=B;
     if(r32(pl+0xa6c)&0x400000)guardedTicks++;
    }
    if(phase==11){
     if(!broodStart)broodStart=frame;
     emerged=r32(npc+0x228);alivePeak=r32(npc+0x230);squashed=r32(npc+0x234);contacts=r32(npc+0x238);
     if(emerged&&!firstYoung)firstYoung=frame;
     if(emerged>16&&!secondYoung)secondYoung=frame;
     if(frame%30==0)fprintf(stderr,"BROOD f=%u t=%u born=%u live=%u peak=%u kills=%u hits=%u d=%.1f hp=%u\n",
       frame,tick,emerged,r32(npc+0x22c),alivePeak,squashed,contacts,dist,r16(save+0x36));
     if(record==1&&frame%36==0){
      char fileName[48];sprintf(fileName,"brood-%u.ppm",frame);
      FILE*f=fopen(fileName,"wb");fprintf(f,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,f);fclose(f);
     }
     buttons=Z;
     if(tick<=24&&dist<310)stick_y=29600;
     if(tick>=47&&tick<=59)stick_x=-25000;
     if(tick>=60&&tick<=82)buttons|=B;
     if(tick>89&&tick<130){
      stick_x=23500;
      if(tick<=93)buttons|=A;
      if(tick>=106&&tick%14<3)buttons|=B;
     }
     if(tick>=130&&tick<153&&dist>195)stick_y=-24500;
     if(tick>=155&&tick<180&&dist<335)stick_y=28800;
     if(tick>=177&&tick<=195)buttons|=B;
     if(tick>=202&&tick<241){
      stick_x=-26700;
      if(tick<207)buttons|=A;
      if(tick>=219&&tick%15<3)buttons|=B;
     }
     if(tick>=244&&dist>150)stick_y=-26300;
     if(tick>=246&&tick%16<3)buttons|=B;
    }else if(broodStart&&!broodEnd)broodEnd=frame;
    if(phase==6){
     // Make room for the fall, turn back to watch it and tap Z to centre.
     if(age<14){buttons=Z;stick_y=28500;}
     if(age>=14&&age<=19)toward(p,pl,rf(npc+0x24),rf(npc+0x2c),18500);
     if(age>=20&&age<28)buttons=Z;
     if(age>=30&&age<=37){buttons=Z;stick_x=-19500;}
    }
    if(phase==9&&age>95)toward(p,pl,rf(npc+0x24),rf(npc+0x2c),28000);
    if(phase==7&&frame%54<6)buttons=A;
    if(phase==6&&!r32(npc+0x1c4))stopped=1;
    if(phase==6&&stopped&&r32(npc+0x1c4)&&!audioStart)audioStart=frame;
    if(phase==6&&age==22&&!flames)flames=frame;
    if(phase==6&&age==61&&!lastModel)lastModel=frame;
    if(phase!=oldPhase||(phase==6&&frame%15==0)||(phase==9&&frame%30==0)){
      fprintf(stderr,"ROUTE f=%u phase=%u age=%u hp=%u d=%.1f music=%u addr=%x mesh=%x samples=%zu\n",frame,phase,age,hp,dist,r32(npc+0x1c4),r32(0x800a5fe0+0x132ef0+99*16),r32(npc+0x1e8),audio_frames);
      oldPhase=phase;
    }
    prevPhase=phase;prevMode=mode;
    if(collectedAt&&frame>=collectedAt+310){
      fprintf(stderr,"SWARM start=%u first=%u second=%u end=%u hatched=%u peak=%u kills=%u contacts=%u\n",broodStart,firstYoung,secondYoung,broodEnd,emerged,alivePeak,squashed,contacts);
      fprintf(stderr,"COMPLETE hits=%u shield=%u guards=%u dodges=%u pursuits=%u music=%u flames=%u modelGone=%u pickup=%u audioFrames=%zu videoFrames=%zu\n",hits,guardedTicks,guards,dodges,pursuits,audioStart,flames,lastModel,collectedAt,audio_frames,video_frames);
      break;
    }
   }
   if(record==1&&dead&&frame%24==0&&frame<dead+480){
    char name[64];sprintf(name,"ending-%u.ppm",frame);
    FILE*f=fopen(name,"wb");fprintf(f,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,f);fclose(f);
   }
   if(frame%100==0){memory_stats(p);fprintf(stderr,"SPIDER f=%u phase=%u hp=%u anim=%u pos=%.1f %.1f %.1f player=%.1f %.1f %.1f health=%u target=%x flags=%x BGM=%u/%u\n",frame,phase,hp,r32(npc+0x1a8),rf(npc+0x24),rf(npc+0x28),rf(npc+0x2c),rf(pl+0x24),rf(pl+0x28),rf(pl+0x2c),r16(save+0x36),r32(pl+0x730),r8(save+0xf5b),r8(0x801fc910),r8(0x801fc914));if(record!=2&&frame%300==0){FILE*d=fopen("live-ram.bin","wb");fwrite(ram,1,8388608,d);fclose(d);}if(record==1&&frame%300==0){char name[50];sprintf(name,"shot-%u.ppm",frame);FILE*f=fopen(name,"wb");fprintf(f,"P6\n960 720\n255\n");fwrite(pixels,1,sizeof pixels,f);fclose(f);}}
   if(variant==2&&began&&frame>began+650&&!reentry){fprintf(stderr,"ABANDON hp=%u flags=%x\n",hp,r8(save+0xf5b));reentry=frame;w16(p+0x1887a,0x1000);w8(p+0x1887f,2);w8(p+0x18875,20);}
   if(variant!=9&&(dead||variant==7)&&collectedAt&&frame>collectedAt+250&&!reentry){reentry=frame;w16(p+0x1887a,0x1000);w8(p+0x1887f,2);w8(p+0x18875,20);}
   if(reentry&&frame>reentry+500){fprintf(stderr,"REENTRY phase=%u hp=%u flags=%x\n",phase,hp,r8(save+0xf5b));if(variant==2&&(hp!=60||(r8(save+0xf5b)&8)))return 33;break;}
   if(variant==1&&frame>at+200)break;
  }
  run_frame();
 }
 if(variant==10&&!reloaded)return 36;
 if(video&&pclose(video))return 12;if(audio)fclose(audio);FILE*f=fopen("proof.json","w");fprintf(f,"{\"variant\":%u,\"begin\":%u,\"dead\":%u,\"nativeHits\":%u,\"playerDamageFrames\":%u,\"defeatFlag\":%u,\"minFree\":%u,\"failedFrames\":%u,\"videoFrames\":%zu,\"recordStart\":%u,\"endFrame\":%u,\"arrowsRemaining\":%u,\"maxHealth\":%u,\"heartCollectedFlag\":%u}",variant,began,dead,hits,playerHit,(r8(save+0xf5b)&8)!=0,min_free,failed_frames,video_frames,at,frame,r8(save+0xa1),r16(save+0x34),(r32(play()+0x1e74)>>31)&1);fclose(f);if(record!=2){FILE*d=fopen("ram.bin","wb");fwrite(ram,1,8388608,d);fclose(d);}retro_unload_game();retro_deinit();free(data);return !failed_frames&&(variant!=9||(dead&&collectedAt&&pursuits&&dodges&&guards))?0:10;
}
