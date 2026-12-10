#include "../doctor/runtime.h"
typedef struct{u32 frames[3][16];u32 prop[7];u32 text;u8 script[6],pad[2];u32 musicRom,musicSize;u16 tvHint,woodyHint;u32 body[3];} Models;
typedef struct{u32 a,b;}Gfx;
INLINE void emit(Gfx**p,u32 a,u32 b){(*p)->a=a;(*p)->b=b;++*p;}
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+86*16))
#define FONTT ((u8*)(0x800a5fe0+0x132cd0))
void init(u8*a,u8*p,Models*m){
 int role=AT(s16,a,0x1c);AT(u8,a,0x15e)=0;AT(u8,a,0x11f)=255;
 AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=role>=12&&role<=14?flt(1)/flt(16):flt(1);
 if(role==31){for(u8*q=AT(u8*,p,0x1cfc);q;q=AT(u8*,q,0x12c))if(q!=a&&AT(u16,q,0)==0x31&&AT(s16,q,0x1c)==31){AT(u32,a,0x138)=AT(u32,a,0x13c)=0;return;}AT(s8,a,3)=-1;for(int j=0;j<4;j++)AT(u32,a,0x14c+j*4)=AT(u32,SEQT,j*4);AT(u16,a,0x15c)=AT(u16,FONTT,172);AT(u32,SEQT,0)=m->musicRom;AT(u32,SEQT,4)=m->musicSize;AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;AT(u16,FONTT,172)=AT(u16,FONTT,208);AT(u8,a,0x15e)=1;}
 if(role==12||role==13){AT(u32,a,4)|=9;AT(u8,a,0x11f)=role==12?m->tvHint:m->woodyHint;}
}
void destroy(u8*a,u8*p,Models*m){if(AT(u8,a,0x15e)){for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=AT(u32,a,0x14c+j*4);AT(u16,FONTT,172)=AT(u16,a,0x15c);}}
void update(u8*a,u8*p,Models*m){
 int role=AT(s16,a,0x1c),day=AT(int,SAVE,0x18);
 if(role==31){/* Fit the native fading loading rectangle to this compact throat. */
  for(u8*q=AT(u8*,p,0x1d2c);q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x18){AT(float,q,0x58)=flt(47)/flt(30000);AT(float,q,0x5c)=flt(2)/flt(1100);AT(float,q,0xc4)=flt(22000);}return;
 }
 if(role>=12&&role<=13){AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(role==12?16:4);AT(float,a,0x44)=AT(float,a,0x2c);return;}
 if(role!=8)return;if(day!=1){AT(u32,a,4)&=~9u;return;}
 AT(u32,a,4)|=9;AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(55);AT(float,a,0x44)=AT(float,a,0x2c);
 if(AT(int,a,0x144)){if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,m->script,0,a+0x148))AT(int,a,0x144)=AT(int,a,0x148)=0;}
 else if(FN(int(*)(void*,void*),0x800b8254)(a,p))AT(int,a,0x144)=1;
 else{AT(u16,a,0x116)=m->text;FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(85),0);}
}
void draw(u8*a,u8*p,Models*m){
 int role=AT(s16,a,0x1c),day=AT(int,SAVE,0x18);u32 dl=0;
 if(role<3)dl=m->body[role];
 else if(role==8&&day==1)dl=m->prop[0];else if(role==9&&day==1)dl=m->prop[1];else if(role==10&&day==2)dl=m->prop[2];else if(role==11&&day>=3)dl=m->prop[3];else if(role>=12&&role<=14)dl=m->prop[role-8];
 if(!dl)return;int room=AT(s8,a,3);u32 seg=0;if(AT(s8,p,0x186e0)==room)seg=AT(u32,p,0x186ec);else if(AT(s8,p,0x186f4)==room)seg=AT(u32,p,0x18700);if(!seg)return;
 u8*gfx=AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);Gfx**head=(Gfx**)(gfx+0x2b0);emit(head,0xdb06000c,seg&0x1fffffff);if(role<3)emit(head,0xdb060034,(seg+(m->frames[role][(AT(u32,p,0x18840)/4)&15]&0xffffff))&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,dl);emit(head,0xdb06000c,AT(u32,(u8*)0x801efa00,12));if(role<3)emit(head,0xdb060034,AT(u32,(u8*)0x801efa00,52));
}
