#include "../doctor/runtime.h"
typedef struct{u32 mesh,display,rig,frames,bones,pool;u8 collider[44];u32 scripts[4];u16 text[2];}Models;
typedef struct{u32 a,b;}Gfx;
INLINE void emit(Gfx**p,u32 a,u32 b){(*p)->a=a;(*p)->b=b;++*p;}
#define COLL 0x150
#define TICK 0x19c
#define BUFFER 0x1a0
#define MAT 0x1e0
#define TALK 0x1a4
#define DEAD 0x1a8
#define WHICH 0x1ac
#define FIVE 0x21600001u
#include "../coast-spiders/movement.h"
#include "../coast-spiders/combat.h"
#include "../coast-spiders/swamp_navigation.h"
#include "../coast-spiders/swamp_ambush.h"
INLINE int giant(u8*a){return AT(u16,a,0x1c)&1;}
INLINE Models* chosen(u8*a,Models*i){return i+giant(a);}
void init(u8*a,u8*p,Models*i){
 i=chosen(a,i);AT(int,a,TALK)=AT(int,a,DEAD)=AT(int,a,WHICH)=AT(int,a,0x148)=0;
 if(giant(a)){AT(u32,a,4)=0x11;AT(u8,a,0xb7)=1;if((AT(u32,p,0x1e68)&FIVE)==FIVE){AT(int,a,DEAD)=-1;AT(u32,a,0x138)=AT(u32,a,0x13c)=0;AT(u32,a,4)&=~1;return;}}
 AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);
 AT(int,a,TICK)=AT(int,a,BUFFER)=AT(int,a,MOVE_PHASE)=AT(int,a,0x1b8)=0;AT(float,a,MOVE_SPEED)=flt(0);
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(12));
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+COLL,a,i->collider);
 if(giant(a)){combatInit(a);ambushInit(a);AT(int,p,0x1cb0+AT(u8,a,2)*12+8)=1;AT(u8,a,2)=5;}
}
void destroy(u8*a,u8*p,Models*i){if(AT(int,a,DEAD)<0)return;FN(void(*)(void*,void*),0x800e0fac)(p,a+COLL);}
void update(u8*a,u8*p,Models*i){
 i=chosen(a,i);AT(int,a,TICK)++;
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(giant(a)?18:60);AT(float,a,0x44)=AT(float,a,0x2c);
 if(giant(a)){
  if(AT(int,a,DEAD)){if(++AT(int,a,DEAD)>24)AT(u32,a,0x138)=AT(u32,a,0x13c)=0;AT(u32,a,4)&=~1;return;}
  if(combatHit(a)){
   u32 missing=FIVE&~AT(u32,p,0x1e68);int count=0;
   for(int j=0;j<30;j++)if(missing&(1u<<j)){FN(void(*)(void*,int),0x800b5c00)(p,j);count++;}
   for(int j=0;j<count;j++)FN(void(*)(void*,int),0x80112d7c)(p,0x6e);
   FN(void(*)(void*,int,void*),0x80151df4)(p,i->text[count==5?0:1],0);
   FN(void(*)(int),0x801a3f5c)(FN(int(*)(int),0x8012f5dc)(0x27)>=30?0x922:0x39);
   FN(void(*)(u16,void*,int,void*,void*,void*),0x801a6bbc)(0x3885,a+0xec,4,(void*)0x801d3de0,(void*)0x801d3de0,(void*)0x801d3de8);
   AT(int,a,DEAD)=1;AT(u32,a,4)&=~1;return;
  }
  int falling=swampAmbush(a,p,i);if(!falling&&!combatMove(a,p))swampMove(a,p,i,AT(int,a,TICK));
  combatRegister(a,p,!falling);
 }else{
  int n=AT(u8,SAVE,0x98)==0x36?2:FN(int(*)(int),0x8012f5dc)(0x27)>=30?1:(AT(u8,SAVE,0xf5b)&0x10)?3:0;
  if(AT(int,a,TALK)){
   n=AT(int,a,WHICH);
   if(n==1&&AT(int,a,0x148)>=10)AT(u32,a,0x120)=0;
   if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+i->scripts[n],0,a+0x148)){if(n==1)AT(u32,a,0x120)=0;if(n==0)AT(u8,SAVE,0xf5b)|=0x10;AT(int,a,TALK)=AT(int,a,0x148)=0;}
  }else if(AT(int,a,WHICH)==1&&AT(u8,SAVE,0x98)!=0x36){
   // Item acceptance precedes the inventory write during the native ceremony.
  }else if(FN(int(*)(void*,void*),0x800b8254)(a,p)){
   AT(int,a,WHICH)=n;AT(int,a,TALK)=1;AT(int,a,0x148)=0;
  }else{
   u8*msg=(u8*)i+i->scripts[n];AT(u16,a,0x116)=((int)msg[1]<<8)|msg[2];FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(95),0);
  }
  FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(0),flt(0),flt(0),4);
  FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLL);
  FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+COLL);
 }
}
void draw(u8*a,u8*p,Models*i){
 if(AT(int,a,DEAD))return;i=chosen(a,i);
 u8*mesh=(u8*)i+i->mesh;int tick=AT(int,a,TICK);int f=(giant(a)?tick*(AT(float,a,MOVE_SPEED)>flt(1)?3:1):tick/2)%i->frames,g=(f+1)%i->frames;
 int mix=giant(a)?0:tick&1;AT(int,a,BUFFER)^=1;u8*dst=a+MAT+AT(int,a,BUFFER)*i->bones*64;
 u8*s0=mesh+i->rig+f*i->bones*2,*s1=mesh+i->rig+g*i->bones*2;
 for(int j=0;j<i->bones;j++)for(int k=0;k<16;k++){
  int row=k&3,col=k>>2,x,y;
  int ix0=AT(u16,s0,j*2),ix1=AT(u16,s1,j*2);
  u8 *r0=mesh+i->pool+ix0*24,*r1=mesh+i->pool+ix1*24;
  if(row==3)x=y=col==3?65536:0;
  else{int shift=col<3?2:12;x=(int)AT(s16,r0,col*6+row*2)<<shift;y=(int)AT(s16,r1,col*6+row*2)<<shift;}
  int z=mix?x/2+y/2:x;AT(u16,dst,j*64+k*2)=z>>16;AT(u16,dst,j*64+32+k*2)=z;
 }
 u8*gfx=AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);Gfx**head=(Gfx**)(gfx+0x2b0);
 emit(head,0xdb060030,(u32)dst&0x1fffffff);emit(head,0xdb06002c,(u32)mesh&0x1fffffff);
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
