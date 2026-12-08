#include "schedule_day3.h"
typedef unsigned int u32;typedef unsigned short u16;typedef signed short s16;typedef unsigned char u8;typedef struct{u32 cmd,arg;}Gfx;
#define AT(t,a,o) (*(volatile t*)((u8*)(a)+(o)))
#define FN(t,a) ((t)(a))
#define INLINE static inline __attribute__((always_inline))
INLINE float flt(int x){float y;__asm__("mtc1 %1, %0\n\tcvt.s.w %0, %0":"=f"(y):"r"(x));return y;}
typedef struct{u32 model[2],mask,empty,meshDelta;int cbDelta;u32 script[8];u16 first[4];u16 maskAt[2];u32 drawDelta;u32 rig;u32 paths[6];u32 pathPad;u32 extraScript[8];u16 extraFirst[4];u32 golf;u32 day3Script[10];u16 day3First[5];u16 pad;u32 day3Paths[2];int astroCbDelta;u32 interiorPaths[2];}Info;
_Static_assert(__builtin_offsetof(Info,day3Script)==148,"day3 scripts");
_Static_assert(__builtin_offsetof(Info,day3Paths)==200,"day3 routes");
_Static_assert(__builtin_offsetof(Info,extraScript)==104,"script layout");
_Static_assert(__builtin_offsetof(Info,golf)==144,"golf layout");
#define OldCam(a) AT(s16,a,0x160)
#define OldBg(a) AT(s16,a,0x162)
#define Stage(a) AT(int,a,0x144)
#define Pos(a) AT(int,a,0x148)
#define Timer(a) AT(int,a,0x14c)
#define Lock(a) AT(u8*,a,0x150)
#define Mask(a) AT(int,a,0x154)
#define Role(a) (AT(u16,a,0x1c)&1)
#define Loc(a) (AT(u16,a,0x1c)>>1)
#define Anim(a) AT(u32,a,0x158)
#define Walking(a) AT(u32,a,0x15c)
#define SAVE ((u8*)0x801e6ef0)
INLINE void emit(Gfx**h,u32 cmd,u32 arg){(*h)->cmd=cmd;(*h)->arg=arg;(*h)++;}
INLINE u8* partner(u8*a,u8*p){u8*q=AT(u8*,p,0x1ce4);for(;q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x2b&&AT(u16,q,0x1c)==(AT(u16,a,0x1c)^1))return q;return (void*)0;}
INLINE void focus(u8*a,int lying){AT(s16,a,0x48)=AT(s16,a,0x30);AT(s16,a,0x4a)=AT(s16,a,0x32);AT(s16,a,0x4c)=AT(s16,a,0x34);AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(lying?12:(Role(a)?55:60));AT(float,a,0x44)=AT(float,a,0x2c)-flt(lying?51:0);}
INLINE int valid(int loc,int role){int day=AT(int,SAVE,0x18),time=AT(u16,SAVE,0xc),exploded=AT(u8,SAVE,0xf5b)&0x20;if(AT(u8,SAVE,0x3f42)!=2)return 0;if(day==3){int night=time<0x4000||time>=0xc000;return loc==9?exploded&&!night:loc==10?exploded&&night:loc==11?!exploded&&!night&&time<(role?39868:39845):loc==12?!exploded&&!night&&time>=(role?ASTRO_ENTRY1:ASTRO_ENTRY0):loc==13?!exploded&&night:loc==14?!exploded&&!night&&time>=(role?39868:39845)&&time<(role?ASTRO_ENTRY1:ASTRO_ENTRY0):0;}if(day==2){int night=time<0x4000||time>=0xc000;return loc==5?exploded&&!night:loc==6?exploded&&night:loc==7?!exploded&&!night:loc==8?!exploded&&night:0;}if(day!=1)return 0;switch(loc){case 0:return !exploded&&time>=0x4000&&time<(role?31218:31188);case 4:return !exploded&&time>=0x4000&&time<(role?32745:32722);case 1:return exploded;case 2:return !exploded&&time>=(role?32745:32722)&&time<0xc000;case 3:return !exploded&&(time<0x4000||time>=0xc000);}return 0;}
typedef struct{u16 time,yaw;float x,y,z;}Way;
INLINE void route(u8*a,u8*p,Info*i,int busy){
 int region=Loc(a),index=region==0?Role(a):region==4?2+Role(a):region==2?4+Role(a):region==11?6+Role(a):(region==12||region==14)?8+Role(a):-1;
 Walking(a)=0;if(index<0||busy)return;
 u8*data=(u8*)i+(index<6?i->paths[index]:index<8?i->day3Paths[index-6]:i->interiorPaths[index-8]);int n=AT(int,data,0),t=AT(u16,SAVE,0xc);Way*w=(Way*)(data+4);int j=0;
 while(j<n-2&&t>=w[j+1].time)j++;
 float alpha=t<=w[0].time?flt(0):t>=w[n-1].time?flt(1):flt(t-w[j].time)/flt(w[j+1].time-w[j].time);
 if(t<=w[0].time)j=0;else if(t>=w[n-1].time)j=n-2;
 AT(float,a,0x24)=w[j].x+(w[j+1].x-w[j].x)*alpha;
 AT(float,a,0x28)=w[j].y+(w[j+1].y-w[j].y)*alpha;
 AT(float,a,0x2c)=w[j].z+(w[j+1].z-w[j].z)*alpha;
 if(t>w[0].time&&t<w[n-1].time){Walking(a)=1;int dy=(s16)(w[j].yaw-AT(s16,a,0xbe));if(dy>2048)dy=2048;if(dy< -2048)dy= -2048;AT(s16,a,0x32)=AT(s16,a,0xbe)+=dy;}
 else if(region==12){AT(s16,a,0x32)=AT(s16,a,0xbe)=Role(a)?21100:16000;}
 else if(region==2){AT(s16,a,0x32)=AT(s16,a,0xbe)=Role(a)?-4551:4551;}
 if((region==4&&AT(float,a,0x2c)<flt(-815))||(region==2&&t<w[n-1].time)){
  u8*d=AT(u8*,p,0x1d44);for(;d;d=AT(u8*,d,0x12c))if(AT(u16,d,0)==5&&(AT(u16,d,0x1c)&127)==11)AT(signed char,d,0x1a7)=20;
 }
}
INLINE u8* astronomer(u8*p){u8*q=AT(u8*,p,0x1ce4);for(;q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x124)return q;return (void*)0;}
#define AstroActive(a) AT(s16,a,0x166)
#define AstroYaw(a) AT(s16,a,0x164)
INLINE void astroPose(u8*a,u8*p,int start){
 u8*q=astronomer(p);if(!q)return;
 if(start&&!AstroActive(a)){AstroYaw(a)=AT(s16,q,0x16);AstroActive(a)=1;}
 if(start)AT(s16,q,0x16)=AT(s16,q,0x92);else if(AstroActive(a))AT(s16,q,0x16)=AstroYaw(a);else return;
 u32 previous=AT(u32,(u8*)0x801efa00,24);
 AT(u32,(u8*)0x801efa00,24)=AT(u32,p,0x17d98+AT(u8,q,0x1e)*68)&0x1fffffff;
 FN(int(*)(void*,void*,int,void*),0x8013e578)(q+0x148,(u8*)AT(u32,q,0x138)+0x33c,start?1:0,q+0x298);
 AT(u32,(u8*)0x801efa00,24)=previous;if(!start)AstroActive(a)=0;
}
/* The code guard steps aside for the pair, without learning the player's code. */
INLINE void guardAside(u8*a,u8*p){
 if(Loc(a)!=11||Role(a)||AT(u8,SAVE,0x3f42)!=2)return;
 u8*q=AT(u8*,p,0x1ce4);for(;q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x281)break;
 if(!q||AT(s16,q,0x2c0)!=0)return;
 int t=AT(u16,SAVE,0xc),managed=OldBg(a)==1;
 if(!managed&&(AT(u8,q,0x2ac)||AT(int,SAVE,0x18)!=3||(AT(u8,SAVE,0xf5b)&0x20)||t<39300||t>=39630))return;
 if(!managed){OldBg(a)=1;AT(u8,q,0x2ac)=1;}
 float alpha=t<39350?flt(t-39300)/flt(50):t<39580?flt(1):t<39630?flt(39630-t)/flt(50):flt(0);
 if(t<39300)alpha=flt(0);
 AT(float,q,0x24)=AT(float,q,8)-alpha;
 AT(float,q,0x2c)=AT(float,q,0x10)-flt(50)*alpha;
 int moving=(t>=39300&&t<39350)||(t>=39580&&t<39630);
 int anim=moving?2:t<39630?0:4;
 AT(s16,q,0x32)=AT(s16,q,0xbe)=AT(s16,q,0x16)+(moving?(t<39350?0xc100:0x4100):0);
 if(AT(s16,q,0x2ae)!=anim){
  u32 previous=AT(u32,(u8*)0x801efa00,24);
  AT(u32,(u8*)0x801efa00,24)=AT(u32,p,0x17d98+AT(u8,q,0x1e)*68)&0x1fffffff;
  FN(void(*)(void*,int,float),(u8*)AT(u32,q,0x138)-0x94c)(q,anim,flt(1));
  AT(u32,(u8*)0x801efa00,24)=previous;
 }
 if(t>=39630||t<39300){AT(u8,q,0x2ac)=0;OldBg(a)=-1;}
}
void init(u8*a,u8*p,Info*i){AT(u32,a,0x58)=AT(u32,a,0x5c)=AT(u32,a,0x60)=Role(a)?0x3d691841:0x3d800000;Stage(a)=Pos(a)=Timer(a)=Mask(a)=0;Lock(a)=0;OldCam(a)=-1;OldBg(a)=-1;AstroActive(a)=0;Anim(a)=Role(a)*12;Walking(a)=0;AT(u8,a,0x1f)=0;}
void destroy(u8*a,u8*p,Info*i){if(AstroActive(a))astroPose(a,p,0);u8*b=partner(a,p);if(b&&Lock(b)==a){Lock(b)=0;Stage(b)=0;}}
int launch_cb(u8*a,u8*p){if(Stage(a)==1){Stage(a)=2;Timer(a)=0;AT(float,a,0xc)=AT(float,a,0x28);u8*b=partner(a,p);if(b)AT(float,b,0xc)=AT(float,b,0x28);}return Timer(a)>=65;}
int astro_cb(u8*a,u8*p){u8*q=AT(u8*,p,0x1ce4);for(;q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x124){AT(u8*,a,0x124)=q;return 1;}return 0;}
void update(u8*a,u8*p,Info*i){
 guardAside(a,p);Anim(a)++;int region=Loc(a),loc=region==14?11:region==4?0:region>=5?region-1:region,role=Role(a);u8*b=partner(a,p);u8*leader=Lock(a);int busy=Stage(a)==1||Stage(a)==2||(leader&&(Stage(leader)==1||Stage(leader)==2));
 if(!valid(Loc(a),role)&&!busy){AT(u32,a,0x13c)=0;AT(u32,a,4)&=~1u;return;}
 if(region==12&&!role){u8*q=astronomer(p);if(q&&AT(s16,q,0x1c)==0){AT(s16,q,0x1c)=3;AT(u32,q,4)&=~0x10000u;}}
 AT(u32,a,0x13c)=(u32)((u8*)i+i->drawDelta);AT(u32,a,4)|=1;AT(s16,a,0xbc)=loc==1?-16384:0;
 if(loc==1)AT(float,a,0x28)=AT(float,a,0xc)+flt(4);
 if(region!=12&&loc!=1&&busy&&Stage(a)!=2&&!(leader&&Stage(leader)==2)){int dy=(s16)(AT(s16,a,0x92)-AT(s16,a,0xbe));if(dy>1536)dy=1536;if(dy< -1536)dy= -1536;AT(s16,a,0xbe)+=dy;}
 route(a,p,i,busy);focus(a,loc==1);if(!b)return;AT(u8*,a,0x124)=b;
 if(leader){if(Stage(leader)==2){int t=Timer(leader);AT(float,a,0x28)=AT(float,a,0xc)+flt(t*16-t*t/10);AT(s16,a,0xc0)=(s16)(t*(role?160:-160));Mask(a)=0;focus(a,0);}return;}
 if(Stage(a)==2){
  int t=++Timer(a);Mask(a)=Mask(b)=0;
  if(t==1){AT(u8,SAVE,0xf5b)|=0x20;u8*wearer=role?a:b;u8*bomb=FN(u8*(*)(void*,void*,int,float,float,float,int,int,int,int),0x800ba9e4)(p+0x1ca0,p,9,AT(float,wearer,0x24),AT(float,wearer,0x28)+flt(54),AT(float,wearer,0x2c),0,0,0,0);if(bomb){AT(s16,bomb,0x1f0)=0;AT(u8,bomb,0x1a0)=0;}}
  AT(float,a,0x28)=AT(float,a,0xc)+flt(t*16-t*t/10);AT(s16,a,0xc0)=(s16)(t*(role?160:-160));
  AT(float,b,0x28)=AT(float,b,0xc)+flt(t*16-t*t/10);AT(s16,b,0xc0)=(s16)(t*(role?-160:160));focus(a,0);focus(b,0);
 }
 if(Stage(a)==1||Stage(a)==2){
  if((region==7||region==12)&&OldCam(a)>=0){u8*cam=AT(u8*,p,0x800);if(cam&&AT(s16,cam,0x142)!=1){AT(u16,cam,0x14a)&=~1u;FN(int(*)(void*,int),0x800df888)(cam,1);}}

  u8*script=(u8*)i+(loc<4?i->script[loc*2+role]:loc<8?i->extraScript[(loc-4)*2+role]:i->day3Script[(loc-8)*2+role]);void*cb=loc==0?(u8*)i+i->cbDelta:region==12?(u8*)i+i->astroCbDelta:(void*)0;
  int done=FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,script,cb,a+0x148);

  if(loc==0&&Stage(a)==1&&Pos(a)>=i->maskAt[role]){Mask(a)=role;Mask(b)=!role;}
  if(loc==7&&Stage(a)==1&&Pos(a)>=9){Mask(a)=role;Mask(b)=!role;Timer(a)++;}
  if(done){if(AstroActive(a))astroPose(a,p,0);if(OldCam(a)>=0){u8*cam=AT(u8*,p,0x800);if(cam){AT(u16,cam,0x14a)&=~1u;FN(int(*)(void*,int),0x800df888)(cam,OldCam(a));AT(s16,cam,0x148)=OldBg(a);}OldCam(a)=-1;}Pos(a)=0;Lock(b)=0;Mask(a)=Mask(b)=0;
   if(loc==0){Stage(a)=Stage(b)=3;AT(u32,a,0x13c)=AT(u32,b,0x13c)=0;AT(u32,a,4)&=~1u;AT(u32,b,4)&=~1u;}
   else Stage(a)=0;
  }return;
 }
 if(Stage(a)==3)return;
 if(FN(int(*)(void*,void*),0x800b8254)(a,p)){Stage(a)=1;Pos(a)=Timer(a)=0;Lock(b)=a;if(region==12)astroPose(a,p,1);AT(u8*,b,0x124)=a;if(region==7||region==12){u8*cam=AT(u8*,p,0x800);if(cam){OldCam(a)=AT(s16,cam,0x142);OldBg(a)=AT(s16,cam,0x148);AT(u16,cam,0x14a)&=~1u;FN(int(*)(void*,int),0x800df888)(cam,1);}}return;}
 if(region==14||(region==12&&AT(u16,SAVE,0xc)<(role?41438:41415)))return;
 if(region==2&&AT(u16,SAVE,0xc)<0x8000)return;
 if(!valid(Loc(b),Role(b)))return;
 AT(u16,a,0x116)=(loc<4?i->first[loc]:loc<8?i->extraFirst[loc-4]:i->day3First[loc-8]);if(!FN(int(*)(void*),0x80123894)(p))FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(90),0);
}
void draw(u8*a,u8*p,Info*i){u8*g=AT(u8*,p,0);Gfx**head=(Gfx**)(g+0x2b0);u8*mesh=(u8*)i+i->meshDelta;
 int reveal=Loc(a)==8&&Mask(a)&&Role(a);int age=Lock(a)?Timer(Lock(a)):Timer(a);
 int f=Loc(a)==1?0:(Walking(a)?48+Anim(a)%24:Anim(a)%48);if(reveal)f=age<8?72+age:80+Anim(a)%48;emit(head,0xdb060030,(u32)(mesh+i->rig+f*1344)&0x1fffffff);
 emit(head,0xdb06002c,(u32)mesh&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->model[Role(a)]);
 if(reveal&&age>=4)FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->golf);
 if(Loc(a)==0||Loc(a)==4){if(Mask(a)&&Role(a)){
  emit(head,0xdb060028,(u32)(mesh+i->mask)&0x1fffffff);emit(head,0xdb060024,(u32)(mesh+i->empty)&0x1fffffff);
  emit(head,0xfb000000,0x000000ff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|(i->mask+4608));
  emit(head,0xdb060028,AT(u32,(u8*)0x801efa00,40));emit(head,0xdb060024,AT(u32,(u8*)0x801efa00,36));
 }
 }
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
