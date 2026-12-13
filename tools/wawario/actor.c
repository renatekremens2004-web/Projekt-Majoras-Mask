#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct{u32 self,update,draw,script,mesh,display,poses,state;u16 greeting,menu;}WInfo;
typedef struct{u32 a,b;}Gfx;
INLINE u8*base(WInfo*i){return (u8*)i-i->self;}
INLINE int active(u8*a,u8*p){return AT(u32,SAVE,0x18)==2&&AT(u16,p,0xa4)==0x15&&AT(u8,SAVE,0x3f42)==2&&AT(u8,a,0x1d8)==2;}
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
INLINE void half(u8*s,int at,int v){AT(u8,s,at)=(u32)v>>8;AT(u8,s,at+1)=v;}
void update(u8*a,u8*p,WInfo*i){
 u8*b=base(i),*s=b+i->script;int on=active(a,p);
 half(s,1,on?i->greeting:0x2b0a);half(s,0x15,on?i->menu:0x2b0b);
 half(s,0x20,on?10:20);half(s,0x28,on?100:200);
 half(s,0x3e,on?-100:-200);half(s,0x4d,on?-10:-20);
 FN(void(*)(void*,void*),b+i->update)(a,p);
 if(active(a,p)){AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(65);AT(float,a,0x44)=AT(float,a,0x2c);}
}
void draw(u8*a,u8*p,WInfo*i){
 u8*b=base(i);if(!active(a,p)){FN(void(*)(void*,void*),b+i->draw)(a,p);return;}
 u8*mesh=b+i->mesh;u32 tick=AT(u32,p,0x18840);int f=(tick/2)%30;u8*dst=b+i->state+(tick&1)*16*64;s16*src=(s16*)(mesh+i->poses+f*16*24);
 for(int j=0;j<16;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){
  int k=col*4+row,v=row==3?(col==3?65536:0):(int)src[j*12+col*3+row]*(col<3?4:4096);
  AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;
 }
 u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);
 emit(head,0xdb06002c,(u32)mesh&0x1fffffff);emit(head,0xdb060030,(u32)dst&0x1fffffff);
 float factor=(flt(1)/flt(16))/AT(float,a,0x58);FN(void(*)(float,float,float,int),0x8018142c)(factor,factor,factor,1);
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
