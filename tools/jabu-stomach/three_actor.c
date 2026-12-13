#include "../doctor/runtime.h"
typedef struct{u32 frames[3][16];u32 prop[7];u32 text;u8 script[6],pad[2];u32 musicRom,musicSize;u16 tvHint,woodyHint;u32 body[3];u32 caps[3][2];} Models;
typedef struct{u32 a,b;}Gfx;
INLINE void emit(Gfx**p,u32 a,u32 b){(*p)->a=a;(*p)->b=b;++*p;}
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+86*16))
#define FONTT ((u8*)(0x800a5fe0+0x132cd0))
/* A native conversation shot inside the small chamber. The generic talk
 * orbit otherwise puts the eye behind the throat wall. */
INLINE void talk_camera_end(u8*a){
 u8*c=AT(u8*,a,0x164);if(!c)return;
 FN(int(*)(void*,int),0x800df888)(c,AT(s16,a,0x168));
 AT(s16,c,0x142)=AT(s16,a,0x168);AT(s16,c,0x144)=AT(s16,a,0x16a);
 AT(s16,c,0x148)=AT(s16,a,0x16c);AT(u16,c,0x14c)=AT(u16,a,0x16e);AT(float,c,0xfc)=AT(float,a,0x170);
 for(int j=0;j<3;j++){AT(float,c,0x50+4*j)=AT(float,a,0x174+4*j);AT(float,c,0x5c+4*j)=AT(float,a,0x180+4*j);AT(float,c,0x74+4*j)=AT(float,a,0x18c+4*j);}
 AT(u32,a,0x164)=0;
}
INLINE void talk_camera(u8*a,u8*p){
 u8*c=AT(u8*,a,0x164);
 if(!c){c=AT(u8*,p,0x800+4*AT(u16,p,0x810));if(!c)return;AT(u8*,a,0x164)=c;
  AT(s16,a,0x168)=AT(s16,c,0x142);AT(s16,a,0x16a)=AT(s16,c,0x144);AT(s16,a,0x16c)=AT(s16,c,0x148);AT(u16,a,0x16e)=AT(u16,c,0x14c);AT(float,a,0x170)=AT(float,c,0xfc);
  for(int j=0;j<3;j++){AT(float,a,0x174+4*j)=AT(float,c,0x50+4*j);AT(float,a,0x180+4*j)=AT(float,c,0x5c+4*j);AT(float,a,0x18c+4*j)=AT(float,c,0x74+4*j);}
  FN(int(*)(void*,int),0x800df888)(c,10);
 }
 AT(s16,c,0x142)=10;AT(s16,c,0x148)=-1;AT(u16,c,0x14c)|=1025;AT(u16,c,0x14a)&=~1u;AT(float,c,0xfc)=flt(58);
 AT(float,c,0x50)=flt(36);AT(float,c,0x54)=flt(-276);AT(float,c,0x58)=flt(-134);
 AT(float,c,0x5c)=AT(float,c,0x74)=flt(85);AT(float,c,0x60)=AT(float,c,0x78)=flt(-262);AT(float,c,0x64)=AT(float,c,0x7c)=flt(8);
}
void init(u8*a,u8*p,Models*m){
 int role=AT(s16,a,0x1c);AT(u8,a,0x15e)=0;AT(u32,a,0x164)=0;if(role<3)AT(u32,a,4)|=0x30;AT(u8,a,0x11f)=255;
 AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=role>=12&&role<=14?flt(1)/flt(16):flt(1);
 if(role==31){for(u8*q=AT(u8*,p,0x1cfc);q;q=AT(u8*,q,0x12c))if(q!=a&&AT(u16,q,0)==0x31&&AT(s16,q,0x1c)==31){AT(u32,a,0x138)=AT(u32,a,0x13c)=0;return;}AT(s8,a,3)=-1;for(int j=0;j<4;j++)AT(u32,a,0x14c+j*4)=AT(u32,SEQT,j*4);AT(u16,a,0x15c)=AT(u16,FONTT,172);AT(u32,SEQT,0)=m->musicRom;AT(u32,SEQT,4)=m->musicSize;AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;AT(u16,FONTT,172)=AT(u16,FONTT,206);AT(u8,a,0x15e)=1;
  /* Keep the native follow camera inside the streamed necks. No eye/at
   * coordinates are set during gameplay; normal collision and C controls remain. */
  u8*n=(u8*)0x801b5bc4,*t=(u8*)0x801b5e10;
  AT(s16,a,0x198)=AT(s16,n,4);AT(s16,a,0x19a)=AT(s16,n,8);AT(s16,a,0x19c)=AT(s16,t,4);AT(s16,a,0x19e)=AT(s16,t,8);
  AT(s16,n,4)=100;AT(s16,n,8)=160;AT(s16,t,4)=110;AT(s16,t,8)=150;
 }
 if(role==12||role==13){AT(u32,a,4)|=9;AT(u8,a,0x11f)=role==12?m->tvHint:m->woodyHint;}
}
void destroy(u8*a,u8*p,Models*m){talk_camera_end(a);if(AT(u8,a,0x15e)){u8*n=(u8*)0x801b5bc4,*t=(u8*)0x801b5e10;AT(s16,n,4)=AT(s16,a,0x198);AT(s16,n,8)=AT(s16,a,0x19a);AT(s16,t,4)=AT(s16,a,0x19c);AT(s16,t,8)=AT(s16,a,0x19e);for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=AT(u32,a,0x14c+j*4);AT(u16,FONTT,172)=AT(u16,a,0x15c);}}
/* Interpolate positions only; native UV/color/material data stays byte exact.
 * Triple buffers keep writes away from the previous in-flight RSP task. */
INLINE u32 skin_pose(u8*p,Models*m,int role,u32 segment){
 u32 tick=AT(u32,p,0x18840),phase=(tick/6)&7;int step=tick%6;
 u32 stride=m->frames[role][1]-m->frames[role][0];
 u8*left=(u8*)(segment+(m->frames[role][phase]&0xffffff));
 u8*right=(u8*)(segment+(m->frames[role][(phase+1)&7]&0xffffff));
 u32 dst=segment+(m->frames[role][7]&0xffffff)+stride*(1+tick%3);
 for(u32 j=0;j<stride;j+=16)for(int k=0;k<6;k+=2)
  AT(s16,(u8*)dst,j+k)=(AT(s16,left,j+k)*(6-step)+AT(s16,right,j+k)*step)/6;
 return dst&0x1fffffff;
}
void update(u8*a,u8*p,Models*m){
 int role=AT(s16,a,0x1c),day=AT(int,SAVE,0x18);
 if(role<3){int room=AT(s8,a,3);u32 seg=0;if(AT(s8,p,0x186e0)==room)seg=AT(u32,p,0x186ec);else if(AT(s8,p,0x186f4)==room)seg=AT(u32,p,0x18700);if(seg){u8*q=(u8*)(seg+(m->body[role]&0xffffff));AT(u32,q,4)=skin_pose(p,m,role,seg);AT(u32,q,20)=AT(u32,(u8*)0x801efa00,52);}return;}
 if(role==31){/* Fit the native fading loading rectangle to this compact throat. */
  for(u8*q=AT(u8*,p,0x1d2c);q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x18){AT(u32,q,0x13c)=0; /* The controller draws the same native fade as a round flesh valve. */}return;
 }
 if(role>=12&&role<=13){AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(role==12?16:4);AT(float,a,0x44)=AT(float,a,0x2c);return;}
 if(role!=8)return;if(day!=1){AT(u32,a,4)&=~9u;return;}
 AT(u32,a,4)|=9;AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(55);AT(float,a,0x44)=AT(float,a,0x2c);
 if(AT(int,a,0x144)){talk_camera(a,p);if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,m->script,0,a+0x148)){AT(int,a,0x144)=AT(int,a,0x148)=0;talk_camera_end(a);}}
 else if(FN(int(*)(void*,void*),0x800b8254)(a,p))AT(int,a,0x144)=1;
 else{AT(u16,a,0x116)=m->text;FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(85),0);}
}
void draw(u8*a,u8*p,Models*m){
 int role=AT(s16,a,0x1c),day=AT(int,SAVE,0x18);u32 dl=0;
 if(role==31){
  int room=AT(s8,p,0x186e0);u32 seg=AT(u32,p,0x186ec);if(room<0||room>2||!seg)return;
  u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2c0);
  for(u8*q=AT(u8*,p,0x1d2c);q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x18){
   int k=AT(u16,q,0x1c)>>10,alpha=AT(u8,q,0x145);
   if(k<2&&alpha&&m->caps[room][k]){emit(head,0xe7000000,0);emit(head,0xdb06000c,seg&0x1fffffff);emit(head,0xfa000000,0xc6bebE00u|alpha);emit(head,0xde000000,m->caps[room][k]);emit(head,0xdb06000c,AT(u32,(u8*)0x801efa00,12));}
  }return;
 }

 if(role<3)return;
 else if(role==8&&day==1)dl=m->prop[0];else if(role==9&&day==1)dl=m->prop[1];else if(role==10&&day==2)dl=m->prop[2];else if(role==11&&day>=3)dl=m->prop[3];else if(role>=12&&role<=14)dl=m->prop[role-8];
 if(!dl)return;int room=AT(s8,a,3);u32 seg=0;if(AT(s8,p,0x186e0)==room)seg=AT(u32,p,0x186ec);else if(AT(s8,p,0x186f4)==room)seg=AT(u32,p,0x18700);if(!seg)return;
 u8*gfx=AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);Gfx**head=(Gfx**)(gfx+0x2b0);emit(head,0xdb06000c,seg&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,dl);emit(head,0xdb06000c,AT(u32,(u8*)0x801efa00,12));
}
