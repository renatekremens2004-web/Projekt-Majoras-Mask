#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct{u32 mesh,display,poses,bones,scripts[2];u16 texts[2];u32 frames[3];u8 collider[44];}Data;
typedef struct{u32 a,b;}Gfx;
#define COLL 0x150
#define TICK 0x19c
#define BUFFER 0x1a0
#define TALK 0x1a4
#define MAT 0x1e0
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
void init(u8*a,u8*p,Data*i){
 if(((AT(u16,a,0x1c)&1)!=0)!=((AT(u8,SAVE,0xf5b)&0x40)!=0)){FN(void(*)(void*),0x800b670c)(a);return;}
 AT(u32,a,4)=0x19;AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(7)/flt(128);AT(int,a,TICK)=AT(int,a,BUFFER)=AT(int,a,TALK)=AT(int,a,0x148)=AT(int,a,0x1a8)=AT(int,a,0x1ac)=0;
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(4));
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+COLL,a,i->collider);AT(int,a,0x1b0)=1;
}
void destroy(u8*a,u8*p,Data*i){if(!AT(int,a,0x1b0))return;FN(void(*)(void*,void*),0x800e0fac)(p,a+COLL);}
void update(u8*a,u8*p,Data*i){

 AT(int,a,TICK)++;AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(14);AT(float,a,0x44)=AT(float,a,0x2c);
 if(AT(int,a,TALK)){
  s16 turn=AT(s16,a,0x92)-AT(s16,a,0xbe);if(turn>1024)turn=1024;if(turn<-1024)turn=-1024;AT(s16,a,0xbe)+=turn;
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+i->scripts[AT(int,a,0x1ac)],0,a+0x148)){AT(int,a,TALK)=AT(int,a,0x148)=0;if(!(AT(u16,a,0x1c)&1))AT(u8,SAVE,0xf5b)|=0x40;}
 }else if(AT(u8,SAVE,0x3f42)==2){
  if(FN(int(*)(void*,void*),0x800b8254)(a,p)){AT(int,a,TALK)=1;AT(int,a,0x148)=0;AT(int,a,0x1ac)=AT(u16,a,0x1c)&1;}
  else{AT(u16,a,0x116)=i->texts[AT(u16,a,0x1c)&1];FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(80),0);}
 }
 FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(0),flt(0),flt(0),4);
 FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLL);FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+COLL);
}
void draw(u8*a,u8*p,Data*i){
 u8*mesh=(u8*)i+i->mesh;int tick=AT(int,a,TICK),mode=AT(int,a,TALK)?2:0;u32 start=mode==2?i->frames[0]+i->frames[1]:mode==1?i->frames[0]:0;
 u32 f=start+(tick/2)%i->frames[mode];AT(int,a,BUFFER)^=1;u8*dst=a+MAT+AT(int,a,BUFFER)*i->bones*64;s16*src=(s16*)(mesh+i->poses+f*i->bones*24);
 for(int j=0;j<i->bones;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){
  int k=col*4+row,v=row==3?(col==3?65536:0):(int)src[j*12+col*3+row]*(col<3?4:4096);
  AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;
 }
 u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);emit(head,0xdb06002c,(u32)mesh&0x1fffffff);emit(head,0xdb060030,(u32)dst&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
