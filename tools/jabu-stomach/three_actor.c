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
 AT(float,c,0x50)=flt(0);AT(float,c,0x54)=flt(-286);AT(float,c,0x58)=flt(-134);
 AT(float,c,0x5c)=AT(float,c,0x74)=flt(40);AT(float,c,0x60)=AT(float,c,0x78)=flt(-218);AT(float,c,0x64)=AT(float,c,0x7c)=flt(48);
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
 if(role==14){AT(u32,a,4)|=9;AT(u32,a,0x144)=AT(u32,a,0x148)=AT(u32,a,0x14c)=0;FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(14));FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+0x1a0,a,&m->frames[2][3]);}
 if(role==12||role==13){AT(u32,a,4)|=9;AT(u8,a,0x11f)=role==12?m->tvHint:m->woodyHint;}
}
void destroy(u8*a,u8*p,Models*m){if(AT(s16,a,0x1c)==14)FN(void(*)(void*,void*),0x800e0fac)(p,a+0x1a0);talk_camera_end(a);if(AT(u8,a,0x15e)){u8*n=(u8*)0x801b5bc4,*t=(u8*)0x801b5e10;AT(s16,n,4)=AT(s16,a,0x198);AT(s16,n,8)=AT(s16,a,0x19a);AT(s16,t,4)=AT(s16,a,0x19c);AT(s16,t,8)=AT(s16,a,0x19e);for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=AT(u32,a,0x14c+j*4);AT(u16,FONTT,172)=AT(u16,a,0x15c);}}
/* One rest bank and three RSP-safe mutable banks replace eight full poses.
 * Vtx.flag stores the per-vertex breathing weight. Duplicated seam vertices
 * use world coordinates, so adjacent rings always deform identically. */
INLINE u32 skin_pose(u8*p,Models*m,int role,u32 segment){
 u32 tick=AT(u32,p,0x18840),count=m->frames[role][1];
 u8*rest=(u8*)(segment+(m->frames[role][0]&0xffffff));
 u8*dst=(u8*)(segment+(m->frames[role][2+tick%3]&0xffffff));
 for(u32 j=0;j<count;j++){
  u8*v=rest+j*16,*d=dst+j*16;int x=AT(s16,v,0),y=AT(s16,v,2),z=AT(s16,v,4),w=AT(u16,v,6);
  float phase=flt((tick*430+z*13)&65535)*flt(1)/flt(65536);
  float wave=FN(float(*)(s16),0x800feb84)((s16)integer(phase*flt(65536)));
  AT(s16,d,0)=x+integer(wave*flt(w)*flt(x)/flt(6500));
  AT(s16,d,2)=y+integer(wave*flt(w)/flt(50));
 }
 return (u32)dst&0x1fffffff;
}
void update(u8*a,u8*p,Models*m){
 int role=AT(s16,a,0x1c),day=AT(int,SAVE,0x18);
 if(role<3){int room=AT(s8,a,3);u32 seg=0;if(AT(s8,p,0x186e0)==room)seg=AT(u32,p,0x186ec);else if(AT(s8,p,0x186f4)==room)seg=AT(u32,p,0x18700);if(seg){u8*q=(u8*)(seg+(m->body[role]&0xffffff));AT(u32,q,4)=skin_pose(p,m,role,seg);AT(u32,q,20)=AT(u32,(u8*)0x801efa00,52);
  u32 tick=AT(u32,p,0x18840),k=tick%3,scroll=(tick/3)&127;
  u8*tile=(u8*)(seg+(m->frames[2][k]&0xffffff));
  AT(u32,tile,0)=0xf2000000|(scroll<<12)|scroll;AT(u32,tile,4)=((scroll+124)<<12)|(scroll+124);
  AT(u32,(u8*)(seg+(m->frames[1][0]&0xffffff)),4)=m->frames[1][1+k];
 }return;}
 if(role==31)return;
 if(role==14){
  u32 seg=AT(u32,p,0x186ec),tick=AT(u32,p,0x18840),t=AT(u32,a,0x144),leg=(t/128)&3,local=t%128;u8*player=AT(u8*,p,0x1ccc);
  float dx=player?AT(float,player,0x24)-AT(float,a,0x24):flt(100),dz=player?AT(float,player,0x2c)-AT(float,a,0x2c):flt(100);int talking=AT(u32,a,0x148)!=0,blocked=talking||dx*dx+dz*dz<flt(28*28);
  if(!blocked)AT(u32,a,0x144)=t+1;
  int x=leg==0?104:leg==1?75:leg==2?55:85,z=leg==0?-735:leg==1?-685:leg==2?-705:-755;
  int X=leg==0?75:leg==1?55:leg==2?85:104,Z=leg==0?-685:leg==1?-705:leg==2?-755:-735;
  float f=flt(local<64?local:64)/flt(64);f=f*f*(flt(3)-flt(2)*f);AT(float,a,0x24)=flt(x)+flt(X-x)*f;AT(float,a,0x2c)=flt(z)+flt(Z-z)*f;
  int walk=local<64&&!blocked,blend=walk?(local<8?local:local>56?64-local:8):0;
  int q=16384*(X>x?X-x:x-X)/((X>x?X-x:x-X)+(Z>z?Z-z:z-Z)),yaw=Z<z?32768-q:q;if(X<x)yaw=-yaw;s16 turn=yaw-AT(s16,a,0xbe);if(turn>1024)turn=1024;if(turn<-1024)turn=-1024;if(walk)AT(s16,a,0xbe)+=turn;
  if(talking){int rx=integer(dx),rz=integer(dz),ax=rx<0?-rx:rx,az=rz<0?-rz:rz,q=16384*ax/(ax+az?ax+az:1),yaw=rz<0?32768-q:q;if(rx<0)yaw=-yaw;s16 turn=yaw-AT(s16,a,0xbe);if(turn>1024)turn=1024;if(turn<-1024)turn=-1024;AT(s16,a,0xbe)+=turn;}
  AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(47);AT(float,a,0x44)=AT(float,a,0x2c);
  u8*script=(u8*)&m->frames[1][6+2*(day<=1?0:day==2?1:2)];
  if(script[0]==14){
   if(talking){if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,script,0,a+0x14c))AT(u32,a,0x148)=AT(u32,a,0x14c)=0;}
   else if(FN(int(*)(void*,void*),0x800b8254)(a,p))AT(u32,a,0x148)=1;
   else{AT(u16,a,0x116)=(script[1]<<8)|script[2];FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(65),0);}
  }
  if(!seg)return;u32 n=m->frames[1][15],phase=(tick/16)&3,step=tick%16,wphase=(local/4)&7,wstep=local%4;
  u8*idle=(u8*)(seg+(m->frames[1][4]&0xffffff));u8*walking=(u8*)(seg+(m->frames[1][5]&0xffffff));u8*dst=(u8*)(seg+(m->frames[1][12+tick%3]&0xffffff));
  u8*il=idle+phase*n*10,*ir=idle+((phase+1)&3)*n*10,*wl=walking+wphase*n*10,*wr=walking+((wphase+1)&7)*n*10;
  for(u32 j=0;j<n;j++){
   for(int k=0;k<6;k+=2){int a=(AT(s16,il,j*10+k)*(16-step)+AT(s16,ir,j*10+k)*step)/16,b=(AT(s16,wl,j*10+k)*(4-wstep)+AT(s16,wr,j*10+k)*wstep)/4;AT(s16,dst,j*16+k)=(a*(8-blend)+b*blend)/8;}
   for(int k=0;k<3;k++){int a=(AT(s8,il,j*10+6+k)*(16-step)+AT(s8,ir,j*10+6+k)*step)/16,b=(AT(s8,wl,j*10+6+k)*(4-wstep)+AT(s8,wr,j*10+6+k)*wstep)/4;AT(u8,dst,j*16+12+k)=(a*(8-blend)+b*blend)/8;}
  }
  u8*qdl=(u8*)(seg+(m->prop[6]&0xffffff));AT(u32,qdl,4)=(u32)dst&0x1fffffff;AT(u32,qdl,20)=AT(u32,(u8*)0x801efa00,56);
  FN(void(*)(void*,void*),0x800e7bb8)(a,a+0x1a0);FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+0x1a0);return;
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
 if(role==31)return;
 if(role<3)return;
 else if(role==8&&day==1)dl=m->prop[0];else if(role==9&&day==1)dl=m->prop[1];else if(role==10&&day==2)dl=m->prop[2];else if(role==11&&day>=3)dl=m->prop[3];else if(role>=12&&role<=14)dl=m->prop[role-8];
 if(!dl)return;int room=AT(s8,a,3);u32 seg=0;if(AT(s8,p,0x186e0)==room)seg=AT(u32,p,0x186ec);else if(AT(s8,p,0x186f4)==room)seg=AT(u32,p,0x18700);if(!seg)return;
 u8*gfx=AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);Gfx**head=(Gfx**)(gfx+0x2b0);emit(head,0xdb06000c,seg&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,dl);emit(head,0xdb06000c,AT(u32,(u8*)0x801efa00,12));
}
