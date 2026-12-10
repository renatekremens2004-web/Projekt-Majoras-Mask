#include "../doctor/runtime.h"
typedef struct{u32 mesh,display,rig,frames,bones,pool;u8 collider[44];}Model;
typedef struct{u32 a,b;}Gfx;
#define COLL 0x150
#define TICK 0x19c
#define BUFFER 0x1a0
#define STATE 0x1a4
#define TIMER 0x1a8
#define MAT 0x1e0
#define WEB (0x1e0+47*128)
#include "movement.h"
INLINE int flag(u8*a){return AT(u16,a,0x1c)&31;}
INLINE Model* model(u8*a,Model*i){return i+(AT(u16,a,0x1c)>>5);}
INLINE void kill(u8*a){AT(u32,a,0x138)=AT(u32,a,0x13c)=0;AT(u32,a,4)&=~1;AT(u16,a,0x118)=0;}
INLINE void sfx(u8*a,int id){FN(void(*)(u16,void*,int,void*,void*,void*),0x801a6bbc)(id,a+0xec,4,(void*)0x801d3de0,(void*)0x801d3de0,(void*)0x801d3de8);}
void init(u8*a,u8*p,Model*i){
 AT(int,a,STATE)=-1;if(AT(u32,p,0x1e68)&(1u<<flag(a))){kill(a);return;}
 i=model(a,i);AT(int,a,STATE)=AT(int,a,TIMER)=AT(int,a,TICK)=AT(int,a,BUFFER)=AT(int,a,MOVE_PHASE)=0;AT(float,a,MOVE_SPEED)=flt(0);
 AT(u32,a,4)=0x30;AT(u8,a,0x1f)=2;AT(u8,a,0xb7)=2;AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(16));
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+COLL,a,i->collider);
}
void destroy(u8*a,u8*p,Model*i){if(AT(int,a,STATE)<0)return;FN(void(*)(void*,void*),0x800e0fac)(p,a+COLL);}
void update(u8*a,u8*p,Model*i){
 int state=AT(int,a,STATE);if(state<0)return;u8*pl=AT(u8*,p,0x1ccc);AT(int,a,TICK)++;
 if(!state){float dx=AT(float,pl,0x24)-AT(float,a,8),dz=AT(float,pl,0x2c)-AT(float,a,0x10),dy=AT(float,pl,0x28)-AT(float,a,0xc);
  if(dx*dx+dz*dz<flt(260*260)&&absf(dy)<flt(90)){AT(int,a,STATE)=1;AT(int,a,TIMER)=0;AT(float,a,0x28)=AT(float,a,0xc)+flt(flag(a)==11?174:180);AT(u32,a,4)|=1;sfx(a,0x39c2);}return;}
 if(state==3){if(++AT(int,a,TIMER)>12)kill(a);else{float scale=flt(12-AT(int,a,TIMER))/flt(192);AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=scale;}return;}
 if(AT(u8,a,COLL+0x11)&2){
  int f=flag(a);if(!(AT(u32,p,0x1e68)&(1u<<f))){FN(void(*)(void*,int),0x800b5c00)(p,f);FN(void(*)(void*,int),0x80112d7c)(p,0x6e);int all=FN(int(*)(int),0x8012f5dc)(0x28)>=30;FN(void(*)(void*,int,void*),0x80151df4)(p,all?0xfc:0x52,0);FN(void(*)(int),0x801a3f5c)(all?0x922:0x39);}
  AT(int,a,STATE)=3;AT(int,a,TIMER)=0;AT(u32,a,4)&=~1;sfx(a,0x3885);return;
 }
 int tick=++AT(int,a,TIMER);
 if(state==1){AT(float,a,0x28)-=tick<=80?flt(1):flt(44)/flt(10)+flt(tick-80)/flt(20);if(AT(float,a,0x28)<=AT(float,a,0xc)){AT(float,a,0x28)=AT(float,a,0xc);AT(int,a,STATE)=2;AT(int,a,TIMER)=0;sfx(a,0x39e9);}}
 else spiderMove(a,p,tick,flag(a),0);
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt((AT(u16,a,0x1c)>>5)==0?53:28);AT(float,a,0x44)=AT(float,a,0x2c);
 FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLL);FN(int(*)(void*,void*,void*),0x800e2500)(p,p+0x18884,a+COLL);
}
INLINE void emit(Gfx**p,u32 a,u32 b){(*p)->a=a;(*p)->b=b;++*p;}
void draw(u8*a,u8*p,Model*i){
 if(AT(int,a,STATE)<=0)return;i=model(a,i);u8*mesh=(u8*)i+i->mesh;int tick=AT(int,a,TICK),stride=AT(int,a,STATE)==2&&AT(float,a,MOVE_SPEED)>flt(1)?3:1,f=(tick*stride)%i->frames,g=(f+1)%i->frames,mix=0;AT(int,a,BUFFER)^=1;u8*dst=a+MAT+AT(int,a,BUFFER)*i->bones*64;
 u8*s0=mesh+i->rig+f*i->bones*2,*s1=mesh+i->rig+g*i->bones*2;
 for(int j=0;j<i->bones;j++)for(int k=0;k<16;k++){
  int row=k&3,col=k>>2,x,y;int ix0=AT(u16,s0,j*2),ix1=AT(u16,s1,j*2);u8*r0=mesh+i->pool+ix0*24,*r1=mesh+i->pool+ix1*24;
  if(row==3)x=y=col==3?65536:0;else{int shift=col<3?2:12;x=(int)AT(s16,r0,col*6+row*2)<<shift;y=(int)AT(s16,r1,col*6+row*2)<<shift;}
  int z=mix?x/2+y/2:x;AT(u16,dst,j*64+k*2)=z>>16;AT(u16,dst,j*64+32+k*2)=z;
 }
 u8*gfx=AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);Gfx**head=(Gfx**)(gfx+0x2b0);emit(head,0xdb060030,(u32)dst&0x1fffffff);emit(head,0xdb06002c,(u32)mesh&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);if(AT(int,a,STATE)==1){
  u8*v=a+WEB+AT(int,a,BUFFER)*128;int f=flag(a),ceiling=f==11?240:f==17?270:f==20||f==18?240:f==26?310:270;
  int top=integer((AT(float,a,0xc)+flt(ceiling)-AT(float,a,0x28))*flt(16)),bottom=integer(flt((AT(u16,a,0x1c)>>5)==0?60:30)*flt(16));
  if(top>bottom){for(int j=0;j<8;j++){u8*q=v+j*16;int side=(j&1)?12:-12,yy=j&2?top:bottom;
   AT(s16,q,0)=j<4?side:0;AT(s16,q,2)=yy;AT(s16,q,4)=j<4?0:side;AT(u16,q,6)=0;AT(u32,q,8)=0;AT(u32,q,12)=0xc8c8c8ff;}
   emit(head,0xe7000000,0);emit(head,0xd9fdffff,0);emit(head,0xd7000000,0);emit(head,0xfcffffff,0xfffdf6fb);emit(head,0xfa000000,0xc8c8c8ff);
   emit(head,0x01008010,(u32)v&0x1fffffff);emit(head,0x06000204,0x00040602);emit(head,0x06080a0c,0x000c0e0a);
  }
 }emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
