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
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
INLINE u32 random(u8*a){u32 n=AT(u32,a,RANDOM)*1664525u+1013904223u;AT(u32,a,RANDOM)=n;return n;}
void init(u8*a,u8*p,Data*i){
 AT(u32,a,4)=0x30;AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);
 AT(int,a,TICK)=AT(int,a,FRAME)=AT(int,a,BUFFER)=0;AT(float,a,STEP)=flt(0);
 AT(u32,a,RANDOM)=AT(u32,p,0x18840)+AT(u16,a,0x1c)*65537u+(u32)integer(AT(float,a,0x24))*313u;
 AT(float,a,TARGETX)=AT(float,a,0x24);AT(float,a,TARGETZ)=AT(float,a,0x2c);
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(1));
}
void destroy(u8*a,u8*p,Data*i){}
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
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(4);AT(float,a,0x44)=AT(float,a,0x2c);
}
void draw(u8*a,u8*p,Data*i){
 Model*m=i->models+(AT(u16,a,0x1c)%3);u8*mesh=(u8*)i+m->mesh;int f=AT(float,a,STEP)>flt(0)?AT(int,a,FRAME):0;
 AT(int,a,BUFFER)^=1;u8*dst=a+MTX+AT(int,a,BUFFER)*8*64;s16*src=(s16*)(mesh+m->poses+f*8*24);
 for(int j=0;j<8;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){
  int k=col*4+row,v=row==3?(col==3?65536:0):(int)src[j*12+col*3+row]*(col<3?4:4096);
  AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;
 }
 u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);
 emit(head,0xdb06002c,(u32)mesh&0x1fffffff);emit(head,0xdb060030,(u32)dst&0x1fffffff);
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|m->display);
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
