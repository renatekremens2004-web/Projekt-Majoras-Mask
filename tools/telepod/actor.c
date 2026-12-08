#include "../doctor/runtime.h"
typedef struct{u32 cmd,arg;}Gfx;
typedef struct{int meshDelta;u32 model,poses;int colliderDelta;u16 textId,pad;}PodInfo;
#define STATE(a) AT(int,a,0x144)
#define TIMER(a) AT(int,a,0x148)
#define POS(a) AT(int,a,0x14c)
#define BUFFER(a) AT(int,a,0x150)
#define COL 0x160
#define MTX 0x1c0
void init(u8*a,u8*p,PodInfo*i){
 AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);
 AT(s8,a,0x1f)=0;AT(u8,a,0xb6)=255;AT(s8,a,3)=0;
 STATE(a)=TIMER(a)=POS(a)=BUFFER(a)=0;
 if(AT(u32,p,0x1e5c)&0x80000000u){STATE(a)=3;TIMER(a)=120;AT(u32,p,0x1e5c)|=0x80000000u;}
 AT(s16,a,0x30)=AT(s16,a,0x34)=AT(s16,a,0xbc)=AT(s16,a,0xc0)=0;AT(s16,a,0x32)=AT(s16,a,0xbe)=-16384;
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(55));
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+COL,a,(u8*)i+i->colliderDelta);
}
void destroy(u8*a,u8*p,PodInfo*i){FN(void(*)(void*,void*),0x800e0fac)(p,a+COL);}
void update(u8*a,u8*p,PodInfo*i){
 AT(s16,a,0x30)=AT(s16,a,0x34)=AT(s16,a,0xbc)=AT(s16,a,0xc0)=0;AT(s16,a,0x32)=AT(s16,a,0xbe)=-16384;
 // Focus lies at the door, rather than high above its roof.
 AT(float,a,0x3c)=AT(float,a,0x24)-flt(34);AT(float,a,0x40)=AT(float,a,0x28)+flt(40);AT(float,a,0x44)=AT(float,a,0x2c);
 FN(void(*)(void*,void*),0x800e7bb8)(a,a+COL);
 FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+COL);
 if(STATE(a)==0){
  if(FN(int(*)(void*,void*),0x800b8254)(a,p)){STATE(a)=1;POS(a)=0;}
  else if(!FN(int(*)(void*),0x80123894)(p)){AT(u16,a,0x116)=i->textId;FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(110),0);}
 }else if(STATE(a)==1){
  // Native dialogue completion releases the player; no explanatory textbox.
  u8 end[]={14,i->textId>>8,i->textId&255,12,18,16};
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,end,0,a+0x14c)){STATE(a)=2;TIMER(a)=0;}
 }else if(STATE(a)==2){if(++TIMER(a)>=120){STATE(a)=3;TIMER(a)=120;AT(u32,p,0x1e5c)|=0x80000000u;}}
}
void draw(u8*a,u8*p,PodInfo*i){
 u8*mesh=(u8*)i+i->meshDelta;int t=TIMER(a),pose=t<48?t: t<60?48:t<108?49+t-60:97;
 BUFFER(a)^=1;u8*dst=a+MTX+BUFFER(a)*512;u8*src=mesh+i->poses+pose*512;
 for(int j=0;j<512;j+=4)AT(u32,dst,j)=AT(u32,src,j);
 u8*gfx=AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);Gfx**h=(Gfx**)(gfx+0x2b0);
 (*h)->cmd=0xdb060030;(*h)->arg=(u32)dst&0x1fffffff;(*h)++;
 (*h)->cmd=0xdb06002c;(*h)->arg=(u32)mesh&0x1fffffff;(*h)++;
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->model);
 (*h)->cmd=0xdb06002c;(*h)->arg=AT(u32,(u8*)0x801efa00,44);(*h)++;
 (*h)->cmd=0xdb060030;(*h)->arg=AT(u32,(u8*)0x801efa00,48);(*h)++;
}
