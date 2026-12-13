#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct{u32 a,b;}Gfx;
typedef struct{u32 mesh,display,poses,bones,scripts[9],texts[9],banana,music,size,fontList,freeze;u8 collider[44];u32 cry,crySize,ghostText,ghostMesh,ghostSeq,ghostSize,ghostFont,choiceText,postText;}Data;
typedef struct{
 u32 phase,tick,anim,frame,script,waiting,timer,buffer,collider;
 u32 camera;u16 setting,bg,flags,mode;u16 hud,padHud;float fov,at[3],eye[3],next[3];
 u32 sequence[4],musicChanged,savedBgm,savedEnabled;u16 fontMap,pad;
 float origin[3];u32 owl,enemy,oldUpdate,oldFlags,started;u32 backup[112];float shotAt[3],shotEye[3];
 u32 poseMode,poseFrame,poseBlend,poseReady;s16 poseFrom[72],poseLast[72];u32 crySequence[4],cryChanged;u16 cryFont,padCry;u32 frogStage,frogHits,frogAnim,frogImpact,frogTick,audioLock,oldAudioCutscene;
}State;
_Static_assert(sizeof(State)<=0x700-0x1b0,"actor workspace must not overlap matrices");
_Static_assert(sizeof(Data)==188,"native asset layout");
#define S(a) ((State*)((a)+0x1b0))
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+99*16))
#define FONT ((u8*)(0x800a5fe0+0x132cd0+99*2))
#define GHOSTSEQT (SEQT-(99-0x45)*16)
#define GHOSTFONT (FONT-(99-0x45)*2)
INLINE float clamp01(float x){return x<flt(0)?flt(0):x>flt(1)?flt(1):x;}
INLINE float smooth(float x){x=clamp01(x);return x*x*(flt(3)-flt(2)*x);}
INLINE float lerp(float a,float b,float t){return a+(b-a)*t;}
INLINE s16 heading(float x,float z){float ax=absf(x),az=absf(z);int q=ax+az>flt(0)?integer(flt(16384)*ax/(ax+az)):0;int r=z<flt(0)?32768-q:q;return x<flt(0)?-r:r;}
INLINE void turn(u8*a,s16 target,int max){s16 d=target-AT(s16,a,0xbe);if(d>max)d=max;if(d<-max)d=-max;AT(s16,a,0xbe)+=d;AT(s16,a,0x32)=AT(s16,a,0xbe);}
INLINE void shot(State*s,float ax,float ay,float az,float ex,float ey,float ez){u8*c=(u8*)s->camera;AT(float,c,0x50)=ax;AT(float,c,0x54)=ay;AT(float,c,0x58)=az;AT(float,c,0x5c)=AT(float,c,0x74)=ex;AT(float,c,0x60)=AT(float,c,0x78)=ey;AT(float,c,0x64)=AT(float,c,0x7c)=ez;}
INLINE void seq(u32 cmd){FN(void(*)(u32),0x801a9868)(cmd);}
INLINE void cacheclear(int id){u8*t=(u8*)0x801fafd4;u32 start=AT(u32,t,4),end=start+AT(u32,t,12);if(AT(s16,t,0x1e)==id){AT(s16,t,0x1e)=-1;AT(u32,t,0x14)=AT(u32,t,8)=start;}if(AT(s16,t,0x2a)==id){AT(s16,t,0x2a)=-1;AT(u32,t,0x20)=end;}FN(void(*)(int,int),0x80190298 ) (id,0);}
INLINE void musicstart(Data*i,State*s){
 if(s->musicChanged)return;s->savedBgm=AT(u8,(u8*)0x801fc910,4);s->savedEnabled=AT(u8,(u8*)0x801fc910,0)&0x80;
 cacheclear(99);for(int j=0;j<4;j++)s->sequence[j]=AT(u32,SEQT,j*4);s->fontMap=AT(u16,FONT,0);AT(u16,FONT,0)=i->fontList;
 AT(u32,SEQT,0)=i->music;AT(u32,SEQT,4)=i->size;AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;s->musicChanged=1;seq(0x100100ff);seq(99);
}
INLINE void owlaudiolock(State*s){
 if(!s->audioLock){s->oldAudioCutscene=AT(u8,(u8*)0x801cefe0,0);s->audioLock=1;}
 FN(void(*)(int),0x801a4e1c)(1);
 FN(void(*)(int,int,int,int),0x801a9a90)(0,1,0,0);
 FN(void(*)(int,int,int,int),0x801a9a90)(3,1,0,0);
 if(AT(u8,(u8*)0x801fcd30,0)&0x80)seq(0x130000ff);
}
INLINE void owlaudiounlock(State*s){if(!s->audioLock)return;
 FN(void(*)(int),0x801a4e1c)(s->oldAudioCutscene);
 FN(void(*)(int,int,int,int),0x801a9a90)(0,1,127,5);
 FN(void(*)(int,int,int,int),0x801a9a90)(3,1,127,5);s->audioLock=0;
}
INLINE void ghostmusic(Data*i,State*s){
 if(s->musicChanged)return;s->savedBgm=AT(u8,(u8*)0x801fc910,4);s->savedEnabled=0;
 // Use the native owl fanfare slot and its persistent sequence cache. A
 // temporary third sequence evicts the canyon score beside enemy music.
 cacheclear(0x45);for(int j=0;j<4;j++)s->crySequence[j]=AT(u32,GHOSTSEQT,j*4);s->cryFont=AT(u16,GHOSTFONT,0);
 AT(u16,GHOSTFONT,0)=i->ghostFont;AT(u32,GHOSTSEQT,0)=i->ghostSeq;AT(u32,GHOSTSEQT,4)=i->ghostSize;AT(u32,GHOSTSEQT,8)=0x02010000;AT(u32,GHOSTSEQT,12)=0;
 owlaudiolock(s);s->musicChanged=3;FN(void(*)(int),0x801a3f5c)(0x45);
}
INLINE void owlMusic(State*s){if(s->musicChanged)return;owlaudiolock(s);s->savedBgm=AT(u8,(u8*)0x801fc910,4);s->savedEnabled=AT(u8,(u8*)0x801fc910,0)&0x80;s->musicChanged=2;FN(void(*)(int),0x801a3f5c)(0x45);}
INLINE void musicend(State*s){if(!s->musicChanged)return;if(s->musicChanged==3){seq(0x110000ff);for(int j=0;j<4;j++)AT(u32,GHOSTSEQT,j*4)=s->crySequence[j];AT(u16,GHOSTFONT,0)=s->cryFont;s->savedEnabled=0;}else if(s->musicChanged==2){seq(0x110000ff);s->savedEnabled=0;}else{seq(0x100100ff);FN(void(*)(int),0x8018c354)(99);cacheclear(99);for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=s->sequence[j];AT(u16,FONT,0)=s->fontMap;s->savedEnabled=s->savedBgm!=255?6:0;}s->musicChanged=0;owlaudiounlock(s);}
INLINE void cryend(State*s){if(!s->cryChanged)return;seq(0x110000ff);FN(void(*)(int),0x8018c354)(100);cacheclear(100);for(int j=0;j<4;j++)AT(u32,SEQT+16,j*4)=s->crySequence[j];AT(u16,FONT+2,0)=s->cryFont;s->cryChanged=0;}
INLINE void crystart(Data*i,State*s){if(s->cryChanged)return;cacheclear(100);for(int j=0;j<4;j++)s->crySequence[j]=AT(u32,SEQT+16,j*4);s->cryFont=AT(u16,FONT+2,0);AT(u16,FONT+2,0)=i->fontList;AT(u32,SEQT+16,0)=i->cry;AT(u32,SEQT+16,4)=i->crySize;AT(u32,SEQT+16,8)=0x02020000;AT(u32,SEQT+16,12)=0;s->cryChanged=1;seq(0x01008064);}
INLINE void musicrestore(State*s){if(s->savedEnabled&&!--s->savedEnabled){seq(0x4000007f);seq(s->savedBgm|0x8000);}}
INLINE void hud(int mode){if(AT(u16,SAVE,0x3f22)!=mode){AT(u16,SAVE,0x3f22)=AT(u16,SAVE,0x3f20)=mode;AT(u16,SAVE,0x3f24)=1;}}
INLINE void cameraend(State*s){if(!s->camera)return;u8*c=(u8*)s->camera;FN(int(*)(void*,int),0x800df888)(c,s->setting);AT(s16,c,0x142)=s->setting;AT(s16,c,0x148)=s->bg;AT(u16,c,0x14c)=s->flags;AT(s16,c,0x144)=s->mode;AT(float,c,0xfc)=s->fov;for(int j=0;j<3;j++){AT(float,c,0x50+4*j)=s->at[j];AT(float,c,0x5c+4*j)=s->eye[j];AT(float,c,0x74+4*j)=s->next[j];}s->camera=0;hud(s->hud);}
INLINE void camerastart(u8*a,u8*p,State*s){if(s->camera)return;u8*c=AT(u8*,p,0x800+4*AT(u16,p,0x810));s->hud=AT(u16,SAVE,0x3f22);s->camera=(u32)c;s->setting=AT(s16,c,0x142);s->bg=AT(s16,c,0x148);s->flags=AT(u16,c,0x14c);s->mode=AT(s16,c,0x144);s->fov=AT(float,c,0xfc);for(int j=0;j<3;j++){s->at[j]=AT(float,c,0x50+j*4);s->eye[j]=AT(float,c,0x5c+j*4);s->next[j]=AT(float,c,0x74+j*4);}FN(int(*)(void*,int),0x800df888)(c,10);}
INLINE void camera(u8*a,State*s){if(!s->camera)return;hud(52);u8*c=(u8*)s->camera;int role=AT(u16,a,0x1c);AT(s16,c,0x142)=10;AT(s16,c,0x148)=-1;AT(u16,c,0x14c)|=1025;AT(u16,c,0x14a)&=~1u;AT(float,c,0xfc)=flt(role==8?48:55);
 for(int j=0;j<3;j++){float v=s->origin[j]+flt(j==1?(role>=5?100:50):0);AT(float,c,0x50+j*4)=v;float d=flt(j==0?-180:j==1?(role>=5?175:115):220);if((role==1||role==2||role==5)&&j==0)d=flt(180);if(role==2&&j==2)d=flt(-220);AT(float,c,0x5c+j*4)=AT(float,c,0x74+j*4)=s->origin[j]+d;}}
INLINE void sfx(u8*a,int id){FN(void(*)(void*,int),0x800b8c4c)(a,id);}
INLINE int done(int role){return role<5&&(AT(u8,SAVE,0xf59)&(1<<role));}
INLINE void finish(u8*a,u8*p){State*s=S(a);int role=AT(u16,a,0x1c);cryend(s);musicend(s);cameraend(s);FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,6);if(role<5)AT(u8,SAVE,0xf59)|=1<<role;s->phase=9;hud(50);AT(u32,a,4)&=~1u;}
INLINE void animation(u8*p,u8*a,int skel,u32 address){
 int slot=AT(s8,a,0x1e);if(slot<0||slot>=35)return;u8*obj=AT(u8*,p,0x17d88+12+slot*68+4);u32 old=AT(u32,(u8*)0x801efa00,24);AT(u32,(u8*)0x801efa00,24)=(u32)obj&0x1fffffff;FN(void(*)(void*,void*),0x801378e0)(a+skel,(void*)address);AT(u32,(u8*)0x801efa00,24)=old;
}
INLINE void animationOnce(u8*p,u8*a,int skel,u32 address){
 int slot=AT(s8,a,0x1e);if(slot<0||slot>=35)return;u8*obj=AT(u8*,p,0x17d88+12+slot*68+4);u32 old=AT(u32,(u8*)0x801efa00,24);AT(u32,(u8*)0x801efa00,24)=(u32)obj&0x1fffffff;FN(void(*)(void*,void*),0x801377d0)(a+skel,(void*)address);AT(u32,(u8*)0x801efa00,24)=old;
}
// Actor 0x65 has the same local PAL11 overlay layout as its original code.
// Calls stay relative to the loaded overlay, rather than assuming a RAM address.
INLINE u8* gekkoram(u8*e){u8*t=AT(u8*,e,0x140);return t?AT(u8*,t,16):0;}
INLINE float sins(s16 a){return FN(float(*)(int),0x800feb84)(a);}
INLINE float coss(s16 a){return FN(float(*)(int),0x800feb44)(a);}
INLINE void gekkocall(u8*p,u8*e,u32 offset){
 u8*r=gekkoram(e);int slot=AT(s8,e,0x1e);if(!r||slot<0||slot>=35)return;
 u8*obj=AT(u8*,p,0x17d88+12+slot*68+4);u32 old=AT(u32,(u8*)0x801efa00,24);AT(u32,(u8*)0x801efa00,24)=(u32)obj&0x1fffffff;FN(void(*)(void*),r+offset)(e);AT(u32,(u8*)0x801efa00,24)=old;
}
INLINE void gekkocopy(u8*p,u8*e){AT(u8,e,0x2b1)^=1;gekkocall(p,e,0x3c8);}
INLINE void gekkowave(u8*p,u8*e){gekkocall(p,e,0x105c);gekkocall(p,e,0x4c4);}
INLINE void gekkostatic(u8*e,float blend){
 u8*r=gekkoram(e);if(!r)return;u8*fixed=r+0x8670;u8*v=r+0x9090+AT(u8,e,0x2b1)*162*16;
 for(int k=0;k<162;k++)for(int j=0;j<3;j++){int off=k*16+j*2;AT(s16,v,off)=integer(lerp(flt(AT(s16,v,off)),flt(AT(s16,fixed,off)),blend));}
}
INLINE void gekkoattack(u8*p,u8*e,State*s){
 s->frogAnim=s->frogHits%3;s->frogImpact=0;s->frogTick=0;
 animationOnce(p,e,0x144,s->frogAnim==0?0x0600347c:s->frogAnim==1?0x060070c4:0x06003f28);AT(float,e,0x160)=flt(135)/flt(100);
}
INLINE void enemyrestore(State*s){if(!s->enemy||!s->oldUpdate)return;u8*e=(u8*)s->enemy;for(int j=0;j<103;j++)AT(u32,e,0x144+j*4)=s->backup[j];for(int j=0;j<3;j++){AT(u32,e,0x24+j*4)=s->backup[104+j];AT(u32,e,0x58+j*4)=s->backup[107+j];}AT(u32,e,0x394)=s->backup[110];for(int j=0;j<162;j++)AT(u32,e,0x398+j*4)=AT(u32,(u8*)s-0x1b0,0x700+j*4);u8*r=gekkoram(e);if(r){AT(s16,e,0x2bc)++;FN(void(*)(void*),r+0x105c)(e);FN(void(*)(void*),r+0x4c4)(e);}AT(u32,e,4)=s->oldFlags;AT(u32,e,0x138)=s->oldUpdate;s->oldUpdate=0;}
INLINE void owlend(u8*a,u8*p,State*s,int role){if(s->owl){FN(void(*)(void*),0x800b670c)((void*)s->owl);s->owl=0;}enemyrestore(s);musicend(s);cameraend(s);FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,6);AT(u8,SAVE,0xf5a)|=role==9?32:role==8?16:role==5?4:8;s->phase=9;hud(50);}
INLINE void owlupdate(u8*a,u8*p,Data*i,State*s,int role){
 if(role==9&&s->phase==0&&(!(AT(u32,SAVE,0xbc)&0x8000)||(AT(u8,SAVE,0xf5a)&32)))return;
 if(s->phase==0&&role==8&&(AT(u8,SAVE,0xf5a)&16)){s->phase=9;return;}
 if(s->phase==0&&role!=8&&role!=9&&(AT(u8,SAVE,0xf5a)&(role==5?4:8))){s->phase=9;return;}
 if(s->audioLock)owlaudiolock(s);
 u8*player=AT(u8*,p,0x1ccc);
 if(role==6&&!s->enemy){for(int cat=0;cat<12;cat++)for(u8*q=AT(u8*,p,0x1cb4+cat*12);q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x65){s->enemy=(u32)q;break;}}
 if(role==6&&s->phase==0){u8*e=(u8*)s->enemy;if(!e||AT(void*,e,0x130)||AT(u16,p,0x810)||AT(u32,p,0x1681c)||s->tick<100||AT(u8,e,0x2b0)!=0||AT(float,e,0x5c)<flt(5)/flt(100))return;
  u8*entry=AT(u8*,e,0x140);u8*ram=entry?AT(u8*,entry,16):0;if(!ram)return;u32 profile=AT(u32,entry,20)-AT(u32,entry,8);if(AT(u32,e,0x13c)==AT(u32,ram,profile+28))return;
 }
 if(role==8&&!s->owl){u8*c=p+0x17d88;if(AT(u8,c,8)>=34)return;u8*slot=c+12+34*68;AT(s16,slot,0)=0xfd;AT(u32,slot,4)=(u32)((u8*)i+i->ghostMesh);s->buffer=AT(u8,c,8);AT(u8,c,8)=35;}
 if(!s->owl){s->owl=(u32)FN(void*(*)(void*,void*,int,float,float,float,int,int,int,int),0x800ba9e4)(p+0x1ca0,p,0xaf,s->origin[0],s->origin[1],s->origin[2],0,0,0,(s16)0xf27f);if(role==8)AT(u8,p+0x17d88,8)=s->buffer;if(!s->owl)return;}
 u8*o=(u8*)s->owl;if(AT(void*,o,0x130))return;AT(u32,o,0x138)=(u32)((u8*)i+i->freeze);AT(u32,o,4)|=1u<<20;if(role==8){AT(u32,o,0x13c)=(u32)((u8*)i+i->freeze+40);AT(u32,o,0xc8)=0;}
 if(!s->started){s->started=1;AT(float,o,0x58)=AT(float,o,0x5c)=AT(float,o,0x60)=flt(role==6?17:25)/flt(1000);AT(void*,o,0x3d4)=o+0x2d0;animation(p,o,0x2d0,0x0600cdb0);}
 // Stable upright head and body. Never carry the native upside-down head flags
 // into this independent scene, and never alternate the body's roll sign.
 for(int off=0x3d8;off<=0x3de;off+=2)AT(s16,o,off)=0;AT(u16,o,0x3e8)=0;AT(s16,o,0x3e0)=s->tick%90<3?1:0;
 if(s->phase<2)turn(o,(role==5||role==8||role==9)?AT(s16,o,0x92):-0x1c00,768);
 if(s->phase==0){float dx=AT(float,player,0x24)-s->origin[0],dz=AT(float,player,0x2c)-s->origin[2];if((role==5||role==8||role==9)&&dx*dx+dz*dz>flt(200*200))return;if(role==8&&absf(AT(float,player,0x28)-s->origin[1])>flt(180))return;if(AT(u32,p,0x1681c)||AT(u16,p,0x810))return;
  if(role==6){u8*e=(u8*)s->enemy;s->oldUpdate=AT(u32,e,0x138);s->oldFlags=AT(u32,e,4);for(int j=0;j<103;j++)s->backup[j]=AT(u32,e,0x144+j*4);for(int j=0;j<3;j++){s->backup[104+j]=AT(u32,e,0x24+j*4);s->backup[107+j]=AT(u32,e,0x58+j*4);}s->backup[110]=AT(u32,e,0x394);for(int j=0;j<162;j++)AT(u32,a,0x700+j*4)=AT(u32,e,0x398+j*4);AT(u32,e,0x138)=(u32)((u8*)i+i->freeze);AT(u32,e,4)|=1u<<20;owlMusic(s);}
  if(role==5||role==9)owlMusic(s);if(role==8){ghostmusic(i,s);}
  // Halt canyon enemies so Gibdo collision displacement cannot build up during the long talk.
  camerastart(a,p,s);FN(int(*)(void*,void*,int),role==8?0x800b701c:0x800b6fd0)(p,a,7);FN(void(*)(void*,int,void*),0x80151df4)(p,role==9?i->postText:role==8?i->ghostText:i->texts[role==5?7:8],o);s->phase=1;s->timer=0;
 }
 camera(a,s);
 if(s->phase==1){s->timer++;float h=AT(float,o,0x40);if(s->timer<2||absf(h-AT(float,o,0x28))>flt(300))h=AT(float,o,0x28)+flt(50);
  float x=AT(float,o,0x24),z=AT(float,o,0x2c);s->shotAt[0]=x;s->shotAt[1]=h;s->shotAt[2]=z;s->shotEye[0]=x+flt(role==8?190:role==5?180:-180);s->shotEye[1]=h+flt(role==8?25:45);s->shotEye[2]=z+flt(role==8?260:220);if(role==8){s16 look=AT(s16,o,0x92);h=s->origin[1]+flt(25);s->shotAt[1]=h;s->shotEye[0]=x+sins(look)*flt(250);s->shotEye[1]=s->origin[1]+flt(65);s->shotEye[2]=z+coss(look)*flt(250);}shot(s,x,h,z,s->shotEye[0],s->shotEye[1],s->shotEye[2]);
  int msg=FN(int(*)(void*),0x801529dc)(p+0x4908);int advance=AT(u16,p,0x20)&0x8000;
  if(role!=6&&!s->waiting&&msg==5&&advance){FN(void(*)(void*,int),0x80151e7c)(p,i->choiceText);s->waiting=1;return;}
  /* Gekko interrupts this speech; an understanding/repeat choice has no place here. */
  if((role==6&&!s->waiting&&msg==5&&advance)||(s->waiting&&msg==4&&advance)){
   if(role!=6&&AT(u8,p,0x1692d)!=0){FN(void(*)(void*,int),0x80151e7c)(p,role==9?i->postText:role==8?i->ghostText:i->texts[role==5?7:8]);s->waiting=0;return;}
   AT(u8,SAVE,0xf5a)|=role==9?32:role==8?16:role==5?4:8;
   FN(void(*)(void*),0x80147cc4)(p);s->phase=2;s->waiting=0;s->timer=0;
   if(role==5||role==8||role==9){AT(void*,o,0x3d4)=o+0x190;animationOnce(p,o,0x190,0x0600cb94);}else{u8*e=(u8*)s->enemy;animation(p,e,0x144,0x0600f990);s->frogStage=0;s->frogTick=s->frogHits=0;AT(s16,e,0x2bc)=0;}
  }
 }
 if(s->phase!=2)return;u32 t=++s->timer;
 if(role==5||role==8||role==9){
  // Turn before accelerating, then travel in the same direction as the beak.
  turn(o,(s16)(role==8?0:0x8000),1024);if(t==18)animationOnce(p,o,0x190,0x06001168);if(t==53)animation(p,o,0x190,0x06001adc);
  float flight=flt(t>20?t-20:0),ramp=smooth(flight/flt(24));AT(float,o,0x28)=s->origin[1]+flight*flt(5)*ramp;AT(float,o,0x2c)=s->origin[2]+flight*flt(role==8?9:-9)*ramp;
  shot(s,s->shotAt[0],s->shotAt[1],s->shotAt[2],s->shotEye[0],s->shotEye[1],s->shotEye[2]);if(t>20&&t%15==1)sfx(o,0x3926);if(t>100)owlend(a,p,s,role);return;
 }
 u8*e=(u8*)s->enemy;gekkocopy(p,e);u32 q=++s->frogTick;
 const float cx=flt(1200),cy=flt(-540),cz=flt(-2380);float shake=flt(0);
 // The slime comes to the owl. It closes around his feet before he is yanked
 // off the floor; there is no unsupported flight across the room.
 if(s->frogStage==0){
  float v=smooth(flt(q)/flt(24));float ex=*(float*)&s->backup[104],ey=*(float*)&s->backup[105],ez=*(float*)&s->backup[106];
  AT(float,e,0x24)=lerp(ex,cx,v);AT(float,e,0x28)=lerp(ey,cy+flt(20),v);AT(float,e,0x2c)=lerp(ez,cz,v);
  AT(float,e,0x58)=AT(float,e,0x60)=lerp(flt(15)/flt(100),flt(21)/flt(100),v);AT(float,e,0x5c)=lerp(flt(75)/flt(1000),flt(14)/flt(100),v);
  gekkostatic(e,flt(1)/flt(25-q));gekkocall(p,e,0x4c4);
  if(q==14){sfx(e,0x38d4);AT(void*,o,0x3d4)=o+0x190;animation(p,o,0x190,0x06001adc);AT(float,o,0x1ac)=flt(16)/flt(10);}
  if(q>=24){s->frogStage=1;s->frogTick=0;}
 }else if(s->frogStage==1){
  float v=flt(q)/flt(15);AT(float,e,0x24)=cx;AT(float,e,0x28)=lerp(cy+flt(20),cy,v);AT(float,e,0x2c)=cz;
  AT(float,e,0x58)=AT(float,e,0x60)=lerp(flt(21)/flt(100),flt(15)/flt(100),v);AT(float,e,0x5c)=lerp(flt(14)/flt(100),flt(75)/flt(1000),v);
  AT(float,o,0x24)=lerp(s->origin[0],cx,v*v);AT(float,o,0x28)=lerp(s->origin[1],cy-flt(65),v*v);AT(float,o,0x2c)=lerp(s->origin[2],cz,v*v);AT(s16,o,0xbc)=integer(flt(-1700)*v);
  AT(s16,e,0x2ce)=0;AT(s16,e,0x2d0)=0x2000;AT(s16,e,0x2d2)=0;AT(float,e,0x2d4)=-sins(0x2000)*flt(50)*v;AT(float,e,0x2d8)=flt(-40)*v;AT(float,e,0x2dc)=-coss(0x2000)*flt(50)*v;gekkowave(p,e);
  if(q>=15){s->frogStage=2;s->frogTick=0;AT(void*,o,0x3d4)=o+0x2d0;animation(p,o,0x2d0,0x0600cdb0);gekkoattack(p,e,s);}
 }else if(s->frogStage==2){
  s16 target=0x2000+(s->frogHits/2)*0x2aaa,d=target-AT(s16,e,0x2d0);if(d>2400)d=2400;if(d<-2400)d=-2400;AT(s16,e,0x2d0)+=d;s16 yaw=AT(s16,e,0x2d0);
  AT(float,e,0x2d4)=-sins(yaw)*flt(50);AT(float,e,0x2d8)=flt(-40);AT(float,e,0x2dc)=-coss(yaw)*flt(50);AT(s16,e,0x2ce)=AT(s16,e,0x2d2)=0;
  float f=AT(float,e,0x15c),impact=flt(s->frogAnim==1?9:2);
  if(!s->frogImpact&&f>=impact){s->frogImpact=1;s->frame=9;AT(u16,o,0x11a)=0x9f04;AT(u8,o,0x11c)=4;sfx(e,s->frogAnim==2?0x3966:0x3961);sfx(o,0x3926);}
  float recoil=s->frame?flt(s->frame--)/flt(9):flt(0);shake=recoil*flt(s->frogHits%2?4:-4);
  AT(float,e,0x58)=flt(15)/flt(100)+sins(s->frame*0x3333)*recoil*flt(12)/flt(1000);AT(float,e,0x60)=flt(3)/flt(10)-AT(float,e,0x58);AT(float,e,0x5c)=flt(75)/flt(1000)+coss(s->frame*0x3333)*recoil*flt(7)/flt(1000);
  AT(float,o,0x24)=cx+sins(yaw)*flt(23)*recoil;AT(float,o,0x28)=cy-flt(65)-recoil*flt(4);AT(float,o,0x2c)=cz+coss(yaw)*flt(23)*recoil;AT(s16,o,0xbc)=integer(recoil*flt(-2500));AT(s16,o,0xc0)=integer(recoil*flt(s->frogHits%2?1100:-1100));turn(o,yaw+0x8000,1600);gekkowave(p,e);
  if(q%8==0)sfx(e,0x3939);
  if(f>=AT(float,e,0x154)){
   if(++s->frogHits<14)gekkoattack(p,e,s);
   else{s->frogStage=3;s->frogTick=0;AT(s16,e,0x32)=0x3000;gekkocall(p,e,0x40e4);AT(float,e,0x160)=flt(1);sfx(e,0x3962);}
  }
 }else if(s->frogStage==3){
  // Original throw preparation deforms the same native slime vertices. The
  // final five frames stretch the body in the exact launch direction.
  float u=clamp01(flt(q)/flt(27));s16 yaw=0x3000;AT(s16,e,0x2d0)=yaw;AT(float,e,0x2d4)=-sins(yaw)*flt(50)*(flt(1)-u);AT(float,e,0x2d8)=flt(-40);AT(float,e,0x2dc)=-coss(yaw)*flt(50)*(flt(1)-u);
  AT(float,o,0x24)=cx;AT(float,o,0x28)=cy-flt(65);AT(float,o,0x2c)=cz;AT(s16,o,0xbc)=AT(s16,o,0xc0)=0;
  u8*r=gekkoram(e),*fixed=r+0x8670,*v=r+0x9090+AT(u8,e,0x2b1)*162*16;float scale;
  if(q<=27)scale=flt(1)-coss(integer(flt(q)*flt(32768)/flt(27)));
  else{float burst=(flt(1)-coss(integer(flt(q-27)*flt(32768)/flt(5))))/flt(2);scale=flt(2)-flt(3)*burst;AT(float,o,0x24)=cx+sins(yaw)*flt(160)*burst;AT(float,o,0x28)=cy-flt(65)+flt(80)*burst;AT(float,o,0x2c)=cz+coss(yaw)*flt(160)*burst;if(q==28){sfx(e,0x38d8);sfx(e,0x3961);}}
  for(int k=0;k<162;k++)for(int j=0;j<3;j++){int off=k*16+j*2;float orig=flt(AT(s16,fixed,off));AT(s16,v,off)=integer(orig*(flt(1)-scale*AT(float,e,0x398+k*4)));}gekkocall(p,e,0x4c4);
  if(q>=32){s->frogStage=4;s->frogTick=0;sfx(o,0x3926);AT(void*,o,0x3d4)=o+0x190;animation(p,o,0x190,0x06001adc);AT(float,o,0x1ac)=flt(2);}
 }else{
  // Fast horizontal ejection, tumbling flight, hard floor contact, then a
  // short skid. The owl remains in frame for the whole impact.
  float f=flt(q),flight=f>flt(22)?flt(22):f;s16 yaw=0x3000;float travel=flt(160)+flight*flt(12);
  AT(float,o,0x24)=cx+sins(yaw)*travel;AT(float,o,0x2c)=cz+coss(yaw)*travel;float y=cy+flt(15)+flight*flt(7)-flight*flight*flt(66)/flt(100);AT(float,o,0x28)=y<flt(-665)?flt(-665):y;
  AT(s16,o,0xbc)=q<22?q*2450:integer(flt(22*2450)+flt(1400)*smooth(flt(q-22)/flt(8)));AT(s16,o,0xc0)=q<22?q*550:12100;
  if(q==22){sfx(o,0x2896);sfx(o,0x3926);AT(float,o,0x1ac)=flt(0);}if(q>22){float skid=flt(25)*smooth(flt(q-22)/flt(10));AT(float,o,0x24)+=sins(yaw)*skid;AT(float,o,0x2c)+=coss(yaw)*skid;}
  gekkostatic(e,flt(1)/flt(8));gekkocall(p,e,0x4c4);
  if(q>=42){struct{float pos[3],velocity[3],accel[3];s16 scale,step;u32 prim,env;int life;}fx;for(int j=0;j<3;j++){fx.pos[j]=AT(float,o,0x24+j*4);fx.velocity[j]=flt(j==1?1:0);fx.accel[j]=flt(0);}fx.scale=150;fx.step=15;fx.prim=0xd0d0e0ff;fx.env=0x483058ff;fx.life=16;FN(void(*)(void*,int,int,void*),0x800b09f4)(p,0x20,128,&fx);owlend(a,p,s,role);return;}
 }
 float wide=smooth(flt(t)/flt(12));shot(s,lerp(s->shotAt[0],cx,wide),lerp(s->shotAt[1],cy-flt(10),wide)+shake,lerp(s->shotAt[2],cz,wide),lerp(s->shotEye[0],flt(975),wide),lerp(s->shotEye[1],flt(-420),wide)+shake,lerp(s->shotEye[2],flt(-2650),wide));
 if(s->frogStage==4){float u=smooth(flt(s->frogTick)/flt(10));float x=AT(float,o,0x24),y=AT(float,o,0x28),z=AT(float,o,0x2c);shot(s,lerp(cx,x,u),lerp(cy-flt(10),y+flt(35),u),lerp(cz,z,u),lerp(flt(975),x-flt(240),u),lerp(flt(-420),y+flt(180),u),lerp(flt(-2650),z-flt(290),u));AT(float,((u8*)s->camera),0xfc)=flt(60);}

}

void ghostdraw(u8*o,u8*p,Data*i){
 u8*g=AT(u8*,p,0),*table=AT(u8*,o,0x140),*ram=AT(u8*,table,16);if(!ram)return;
 u32 profile=AT(u32,table,20)-AT(u32,table,8),draw=AT(u32,ram,profile+28);u32 oldSeg=AT(u32,(u8*)0x801efa00,24),oldHead=AT(u32,g,0x2b0);
 AT(u32,(u8*)0x801efa00,24)=(u32)((u8*)i+i->ghostMesh)&0x1fffffff;AT(u32,g,0x2b0)=AT(u32,g,0x2c0);
 Gfx*h=(Gfx*)AT(u32,g,0x2b0);h->a=0xdb060018;h->b=AT(u32,(u8*)0x801efa00,24);AT(u32,g,0x2b0)+=8;
 FN(void(*)(void*,void*),draw)(o,p);AT(u32,g,0x2c0)=AT(u32,g,0x2b0);AT(u32,g,0x2b0)=oldHead;AT(u32,(u8*)0x801efa00,24)=oldSeg;
}
void init(u8*a,u8*p,Data*i){State*s=S(a);u32*q=(u32*)s;for(int j=0;j<sizeof(*s)/4;j++)q[j]=0;int role=AT(u16,a,0x1c);AT(u32,a,4)=0x100019;AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);
 if(role>=5||role==2||role==4)AT(u32,a,4)&=~1u;
 if(role==9&&(AT(u32,SAVE,0xbc)&0x8000)){s->phase=9;return;}
 if(done(role)){FN(void(*)(void*),0x800b670c)(a);return;}for(int j=0;j<3;j++)s->origin[j]=AT(float,a,0x24+j*4);
 if(role<4){FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(20));FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+0x150,a,i->collider);s->collider=1;}
}
void destroy(u8*a,u8*p,Data*i){State*s=S(a);cryend(s);musicend(s);cameraend(s);if(s->phase>=1&&s->phase<9)FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,6);if(s->collider)FN(void(*)(void*,void*),0x800e0fac)(p,a+0x150);if(s->owl)FN(void(*)(void*),0x800b670c)((void*)s->owl);if(AT(u16,a,0x1c)==8){u8*slot=p+0x17d88+12+34*68;if(AT(u32,slot,4)==(u32)((u8*)i+i->ghostMesh)){AT(s16,slot,0)=-1;AT(u32,slot,4)=0;}}enemyrestore(s);}
void freeze(u8*a,u8*p,Data*i){/* Native owl/boss wrapper; animation uses that actor's object dependency. */if(AT(u16,a,0)==0xaf){void*sk=AT(void*,a,0x3d4);if(sk)FN(int(*)(void*),0x80137070)(sk);}else if(AT(u16,a,0)==0x65)AT(u8,a,0x2b2)=FN(int(*)(void*),0x80137070)(a+0x144);}
void update(u8*a,u8*p,Data*i){State*s=S(a);s->tick++;int role=AT(u16,a,0x1c);u8*player=AT(u8*,p,0x1ccc);if(!player)return;
 if(role==7)return;
 if(s->phase==9){musicrestore(s);return;}
 if(role>=5){owlupdate(a,p,i,s,role);return;}
 if(role==2){if(AT(u32,p,0x1e68)&(1u<<27))AT(u8,SAVE,0xf5a)|=1;if(!(AT(u8,SAVE,0xf5a)&1))return;AT(u32,a,4)|=1;}
 if(role==4){if(!(AT(u8,SAVE,0xf2f)&0x80))return;if(s->phase==0){for(int j=0;j<3;j++){float v=AT(float,player,0x24+j*4)+flt(j==0?90:0);AT(float,a,0x24+j*4)=s->origin[j]=v;}s->started=1;}if(s->phase==0&&(AT(u32,p,0x1681c)||AT(u32,SAVE,8)))return;}
 s->frame++;s->anim=s->phase==1?2:0;
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(55);AT(float,a,0x44)=AT(float,a,0x2c);
 if(s->phase==0){
  int accepted=role==4?s->tick>90:FN(int(*)(void*,void*),0x800b8254)(a,p);
  if(accepted){s->phase=1;s->script=0;s->waiting=role!=4&&AT(u8,SAVE,0x20)!=2;
   /* Latch ownership before the native gift changes the inventory. Offering an
      already-owned arrow skips its textbox, so that path must skip its wait. */
   if(role==2)s->started=AT(u8,SAVE,0x73)==3;
   if(!s->waiting){camerastart(a,p,s);musicstart(i,s);if(role==4)FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,7);} }
  else if(AT(u8,SAVE,0x3f42)==2){AT(u16,a,0x116)=i->texts[AT(u8,SAVE,0x20)==2?(role==2?3:role==3?5:role+1):0];FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(role==1?210:130),0);}
 }
 if(s->phase==1){
  int idx=s->waiting?0:role==2?(s->started?4:3):role==3?5:role==4?6:role+1;
  if(!s->waiting){
   /* The reward must use the native get-item camera and acceptance. */
   if(role==2&&s->script>=5)cameraend(s);else{camera(a,s);if(role==3){shot(s,flt(60),flt(2685),flt(210),flt(340),flt(2850),flt(470));AT(float,((u8*)s->camera),0xfc)=flt(60);}}
  }
  s16 turn=AT(s16,a,0x92)-AT(s16,a,0xbe);if(turn>1024)turn=1024;if(turn<-1024)turn=-1024;AT(s16,a,0xbe)+=turn;
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+i->scripts[idx],0,&s->script)){
   if(s->waiting){s->phase=s->script=0;return;}
   if(role==2)AT(u8,SAVE,0xf5a)|=2;
   if(role==4){finish(a,p);return;}
   s->phase=2;s->timer=0;s->anim=1;s->frame=0;camerastart(a,p,s);FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,7);
  }
 }
 if(s->phase==2){u32 t=++s->timer;camera(a,s);s->anim=1;float oldx=AT(float,a,0x24),oldz=AT(float,a,0x2c);
  if(role==0||role==2){float u=clamp01(flt(t)/flt(100));if(role==0){AT(float,a,0x24)=s->origin[0]-flt(420)*smooth(u);float z=flt(1)-u;AT(float,a,0x2c)=s->origin[2]-flt(180)*(flt(1)-z*z*z);}else AT(float,a,0x2c)=s->origin[2]-flt(450)*smooth(u);turn(a,heading(AT(float,a,0x24)-oldx,AT(float,a,0x2c)-oldz),1800);if(t%9==3)sfx(a,0x800);if(t>100)finish(a,p);}
  else if(role==1){
   // Close view: the foot reaches the supplied peel, skids, then the camera
   // opens to include the body and the whirlpool before the long fall.
   float wide=smooth((flt(t)-flt(30))/flt(18));shot(s,lerp(flt(-80),flt(-20),wide),lerp(flt(238),flt(120),wide),lerp(flt(585),flt(400),wide),lerp(flt(-260),flt(420),wide),lerp(flt(340),flt(420),wide),lerp(flt(450),flt(820),wide));
   if(t<=16){AT(float,a,0x2c)=s->origin[2]-flt(55)*smooth(flt(t)/flt(16));turn(a,(s16)0x8000,1800);}
   else if(t<=34){u32 q=t-16;float u=smooth(flt(q)/flt(18));s->anim=3;AT(float,a,0x24)=s->origin[0]+flt(34)*u;AT(float,a,0x2c)=s->origin[2]-flt(55)-flt(15)*u;AT(s16,a,0xbc)=integer(flt(-5000)*u);if(q==1)sfx(a,0x840);
    for(int cat=0;cat<12;cat++)for(u8*b=AT(u8*,p,0x1cb4+cat*12);b;b=AT(u8*,b,0x12c))if(AT(u16,b,0)==0x52&&AT(u16,b,0x1c)==7){AT(float,b,0x24)=flt(-80)+flt(22)*u;AT(float,b,0x2c)=flt(585)-flt(10)*u;}
   }else{u32 q=t-34;float f=flt(q);s->anim=3;AT(float,a,0x24)=s->origin[0]+flt(34)+f*flt(2);AT(float,a,0x28)=s->origin[1]+f*flt(7)-f*f*flt(32)/flt(100);AT(float,a,0x2c)=s->origin[2]-flt(70)-f*flt(9);AT(s16,a,0xbc)=-5000+q*240;AT(s16,a,0xc0)=q*170;if(q==1)crystart(i,s);if(q==45){sfx(a,0x28c5);struct{float pos[3];u8 type,color;s16 scale;u32 prim,env;}fx;fx.pos[0]=AT(float,a,0x24);fx.pos[1]=flt(-120);fx.pos[2]=AT(float,a,0x2c);fx.type=1;fx.color=0;fx.scale=600;fx.prim=fx.env=0;FN(void(*)(void*,int,int,void*),0x800b09f4)(p,0xa,128,&fx);}if(q>78)finish(a,p);}
  }else if(role==3){
   shot(s,flt(0),flt(2600),flt(80),flt(380),flt(2860),flt(430));AT(float,((u8*)s->camera),0xfc)=flt(64);
   float f=flt(t);s->anim=4;float approach=clamp01(f/flt(24));AT(float,a,0x24)=s->origin[0]*(flt(1)-approach);AT(float,a,0x2c)=s->origin[2]*(flt(1)-approach);AT(float,a,0x28)=s->origin[1]+f*flt(8)-f*f*flt(34)/flt(100);turn(a,(s16)0x9000,1400);if(t==28)crystart(i,s);if(t>100)finish(a,p);
  }
 }
 if(s->collider&&s->phase<2){FN(void(*)(void*,void*),0x800e7bb8)(a,a+0x150);FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+0x150);}
}
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
void draw(u8*a,u8*p,Data*i){State*s=S(a);int role=AT(u16,a,0x1c);if(s->phase==9||role>=5&&role!=7)return;if(role==2&&(!(AT(u8,SAVE,0xf5a)&1)||AT(u32,p,0x1681c)&&AT(u16,p,0x16810)==0x2c))return;if(role==4&&(!(AT(u8,SAVE,0xf2f)&0x80)||!s->started))return;if(role==7&&(AT(u8,SAVE,0xf59)&2))return;
 u8*mesh=(u8*)i+i->mesh;u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);emit(head,0xdb06002c,(u32)mesh&0x1fffffff);
 if(role==7){FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->banana);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));return;}
 u32 mode=s->anim;if(!s->poseReady){s->poseMode=mode;s->poseReady=1;}if(mode!=s->poseMode){for(int k=0;k<72;k++)s->poseFrom[k]=s->poseLast[k];s->poseMode=mode;s->poseFrame=0;s->poseBlend=6;}
 s->poseFrame+=mode==1?1024:mode==3?768:mode==2?512:256;u32 f=(s->poseFrame>>8)%64,next=(f+1)%64;float alpha=flt(s->poseFrame&255)/flt(256),blend=s->poseBlend?flt(7-s->poseBlend)/flt(6):flt(1);
 s16*src=(s16*)(mesh+i->poses+(mode*64+f)*i->bones*24);s16*dstpose=(s16*)(mesh+i->poses+(mode*64+next)*i->bones*24);s->buffer^=1;u8*dst=a+0x700+s->buffer*i->bones*64;
 for(int j=0;j<i->bones;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){int k=col*4+row,v;if(row==3)v=col==3?65536:0;else{int n=j*12+col*3+row;float z=lerp(flt(src[n]),flt(dstpose[n]),alpha);if(s->poseBlend)z=lerp(flt(s->poseFrom[n]),z,blend);s->poseLast[n]=integer(z);v=s->poseLast[n]*(col<3?4:4096);}AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;}
 if(s->poseBlend)s->poseBlend--;
 emit(head,0xdb060030,(u32)dst&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
