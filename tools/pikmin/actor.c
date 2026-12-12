#include "../doctor/runtime.h"
typedef struct{u32 mesh,display,poses;}Model;
typedef struct{Model models[3];}Data;
typedef struct{u32 a,b;}Gfx;
#define TICK 0x144
#define RANDOM 0x148
#define TARGETX 0x14c
#define TARGETZ 0x150
#define STEP 0x154
#define FRAME 0x158
#define BUFFER 0x15c
#define MTX 0x160
#define CARGO 0x560
#define CARGO_STATE 0x564 // 0: scheduled, 1: held, 2: empty/spent this visit
#define CARGO_DELAY 0x568
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
INLINE u32 random(u8*a){u32 n=AT(u32,a,RANDOM)*1664525u+1013904223u;AT(u32,a,RANDOM)=n;return n;}
INLINE float sine(int angle){float x=flt((s16)angle)/flt(32768),v=flt(4)*x*(flt(1)-absf(x));return v*(flt(775)/flt(1000)+flt(225)/flt(1000)*absf(v));}
INLINE u8*liveCargo(u8*a,u8*p){u8*q=AT(u8*,a,CARGO);if(!q)return 0;for(u8*r=AT(u8*,p,0x1cb4+8*12);r;r=AT(u8*,r,0x12c))if(r==q)return AT(u32,r,0x138)?r:0;return 0;}
// One native EnItem00 at most; its normal update performs the actual pickup.
// Positive heart lifetime selects the always-loaded drop sprite, not a GI object.
INLINE void cargo(u8*a,u8*p){
 int state=AT(int,a,CARGO_STATE);if(state>=2)return;
 if(!state){
  if(--AT(int,a,CARGO_DELAY)>0)return;
  int room=AT(s8,a,3),type=(room==1||room==9)?3:room==3?1:0;
  u8*q=FN(u8*(*)(void*,void*,int,float,float,float,int,int,int,int),0x800ba9e4)(p+0x1ca0,p,0xe,AT(float,a,0x24),AT(float,a,0x28)+flt(4),AT(float,a,0x2c),0,0,0,type);
  AT(u8*,a,CARGO)=q;AT(int,a,CARGO_STATE)=q?1:2;
  if(!q)return;
  AT(s16,q,0x14c)=2;AT(s16,q,0x152)=type==3?32767:-1;AT(float,q,0x154)=flt(type==3?6:4)/flt(1000);AT(float,q,0xc0+4)=flt(0);AT(u8,q,0xd0)=0;
 }
 u8*q=liveCargo(a,p);if(!q){AT(u32,a,CARGO)=0;AT(int,a,CARGO_STATE)=2;return;}
 if(AT(s16,q,0x14c)>2){AT(u32,a,CARGO)=0;AT(int,a,CARGO_STATE)=2;return;}
 int yaw=AT(s16,a,0xbe);AT(float,q,0x24)=AT(float,a,0x24)+sine(yaw)*flt(2);AT(float,q,0x28)=AT(float,a,0x28)+flt(AT(s16,q,0x1c)==3?38:32)/flt(10);AT(float,q,0x2c)=AT(float,a,0x2c)+sine(yaw+0x4000)*flt(2);
 AT(float,q,0x64)=AT(float,q,0x68)=AT(float,q,0x6c)=AT(float,q,0x70)=AT(float,q,0x74)=flt(0);AT(float,q,0xc4)=flt(0);AT(s16,q,0x152)=AT(s16,q,0x1c)==3?32767:-1;AT(s16,q,0x14e)=0;
 float scale=AT(float,q,0x154);AT(float,q,0x58)=AT(float,q,0x5c)=AT(float,q,0x60)=scale;
 u8*pl=AT(u8*,p,0x1ccc);float dx=AT(float,pl,0x24)-AT(float,q,0x24),dz=AT(float,pl,0x2c)-AT(float,q,0x2c);
 AT(s16,q,0x14c)=dx*dx+dz*dz<flt(6*6)&&absf(AT(float,pl,0x28)-AT(float,a,0x28))<flt(20)?0:2;
}
void init(u8*a,u8*p,Data*i){
 AT(u32,a,4)=0x30;AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);
 AT(int,a,TICK)=AT(int,a,FRAME)=AT(int,a,BUFFER)=0;AT(float,a,STEP)=flt(0);
 AT(u32,a,RANDOM)=AT(u32,p,0x18840)+AT(u16,a,0x1c)*65537u+(u32)integer(AT(float,a,0x24))*313u;
 int room=AT(s8,a,3),carrier=room==0?0:room==1?1:room==3?2:0;AT(u32,a,CARGO)=0;AT(int,a,CARGO_STATE)=(AT(u16,a,0x1c)%3)==carrier?0:2;AT(int,a,CARGO_DELAY)=60+random(a)%80;
 AT(float,a,TARGETX)=AT(float,a,0x24);AT(float,a,TARGETZ)=AT(float,a,0x2c);
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(1));
}
void destroy(u8*a,u8*p,Data*i){u8*q=liveCargo(a,p);if(q&&AT(int,a,CARGO_STATE)==1&&AT(s16,q,0x14c)<=2)FN(void(*)(void*),0x800b670c)(q);}
void update(u8*a,u8*p,Data*i){
 int tick=++AT(int,a,TICK);float x=AT(float,a,0x24),y=AT(float,a,0x28),z=AT(float,a,0x2c);
 float dx=AT(float,a,TARGETX)-x,dz=AT(float,a,TARGETZ)-z,d=dx*dx+dz*dz;
 AT(float,a,STEP)=flt(0);
 if(d<flt(1)||tick%150==0){AT(float,a,TARGETX)=AT(float,a,8)+flt((int)(random(a)%25)-12);AT(float,a,TARGETZ)=AT(float,a,16)+flt((int)(random(a)%25)-12);}
 else if(tick%160>24){
  float len=rootf(d),speed=flt(15)/flt(100);AT(float,a,0x24)+=dx*speed/len;AT(float,a,0x2c)+=dz*speed/len;AT(float,a,0x28)-=flt(1);
  FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(4),flt(1),flt(4),0x205);
  if(!(AT(u16,a,0x90)&1)||absf(AT(float,a,0x28)-y)>flt(3)||(AT(u16,a,0x90)&8)){
   AT(float,a,0x24)=x;AT(float,a,0x28)=y;AT(float,a,0x2c)=z;AT(float,a,TARGETX)=AT(float,a,8);AT(float,a,TARGETZ)=AT(float,a,16);
  }else{
   AT(float,a,STEP)=speed;AT(int,a,FRAME)=(AT(int,a,FRAME)+2)&31;
   s16 desired=FN(s16(*)(float,float),0x80180f74)(dz,dx),turn=desired-AT(s16,a,0xbe);if(turn>2048)turn=2048;if(turn<-2048)turn=-2048;AT(s16,a,0x32)=AT(s16,a,0xbe)+=turn;
  }
 }
 cargo(a,p);
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(4);AT(float,a,0x44)=AT(float,a,0x2c);
}
void draw(u8*a,u8*p,Data*i){
 Model*m=i->models+(AT(u16,a,0x1c)%3);u8*mesh=(u8*)i+m->mesh;int f=AT(float,a,STEP)>flt(0)?AT(int,a,FRAME):0;
 AT(int,a,BUFFER)^=1;u8*dst=a+MTX+AT(int,a,BUFFER)*8*64;if(AT(int,a,CARGO_STATE)==1)f+=32;s16*src=(s16*)(mesh+m->poses+f*8*24);
 for(int j=0;j<8;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){
  int k=col*4+row,v=row==3?(col==3?65536:0):(int)src[j*12+col*3+row]*(col<3?4:4096);
  AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;
 }
 u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);
 emit(head,0xdb06002c,(u32)mesh&0x1fffffff);emit(head,0xdb060030,(u32)dst&0x1fffffff);
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|m->display);
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
