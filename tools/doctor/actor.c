#include "runtime.h"
typedef struct{u32 cmd,arg;}Gfx;
#define Stage(a) AT(int,a,0x144)
#define ScriptPos(a) AT(int,a,0x148)
#define Script(a) AT(int,a,0x14c)
#define Frame(a) AT(u32,a,0x150)
#define Walk(a) AT(float,a,0x154)
#define Last(a) AT(u32,a,0x158)
#define WasTime(a) AT(u32,a,0x15c)
#define MatrixBuffer(a) AT(u32,a,0x160)
#define PhaseIndex(a) AT(int,a,0x164)
#define Guard(a) AT(u8*,a,0x168)
#define COLLIDER 0x170
#define MTX 0x1d0
#define BLOCK 0xbd0
#define SIZE 0xc20
INLINE void emit(Gfx**h,u32 cmd,u32 arg){(*h)->cmd=cmd;(*h)->arg=arg;(*h)++;}
INLINE void guardAnimation(u8*q,u8*p,int anim){
 if(AT(s16,q,0x2ae)==anim)return;
 u32 old=AT(u32,(u8*)0x801efa00,24);AT(u32,(u8*)0x801efa00,24)=AT(u32,p,0x17d98+AT(u8,q,0x1e)*68)&0x1fffffff;
 FN(void(*)(void*,int,float),(u8*)AT(u32,q,0x138)-0x94c)(q,anim,flt(1));AT(u32,(u8*)0x801efa00,24)=old;
}
INLINE void restoreGuard(u8*a,u8*p){
 u8*q=Guard(a);if(!q)return;
 u8*live=AT(u8*,p,0x1ce4);for(;live&&live!=q;live=AT(u8*,live,0x12c));
 if(!live||AT(u16,q,0)!=0x281||!AT(u32,q,0x138)){Guard(a)=0;return;}
 AT(float,q,0x24)=AT(float,q,8);AT(float,q,0x2c)=AT(float,q,0x10);AT(s16,q,0x32)=AT(s16,q,0xbe)=AT(s16,q,0x16);AT(u8,q,0x2ac)=0;
 guardAnimation(q,p,4);Guard(a)=0;
}
INLINE void passGuard(u8*a,u8*p){
 if(AT(u16,p,0xa4)!=0x6c)return;
 float x=AT(float,a,0x24),z=AT(float,a,0x2c);
 if(x<flt(1250)||x>flt(1520)||z<flt(-1840)||z>flt(-1730)){restoreGuard(a,p);return;}
 u8*q=Guard(a);
 if(!q){q=AT(u8*,p,0x1ce4);for(;q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x281)break;
  if(!q||AT(u8,q,0x2ac)||AT(s16,q,0x2c0))return;Guard(a)=q;AT(u8,q,0x2ac)=1;
 }
 float alpha=x<flt(1320)?(x-flt(1250))/flt(70):x>flt(1450)?(flt(1520)-x)/flt(70):flt(1);
 AT(float,q,0x24)=AT(float,q,8)-alpha;AT(float,q,0x2c)=AT(float,q,0x10)-flt(50)*alpha;
 int moving=alpha<flt(1);guardAnimation(q,p,moving?2:0);AT(s16,q,0x32)=AT(s16,q,0xbe)=AT(s16,q,0x16)+(moving?AT(s16,a,0xbe)>0?0xc100:0x4100:0);
 /* The visual greeting must never let a Deku player bypass the password.
    Cover the full narrow throat just behind the guard, including its edges.
    Its owner is this Doctor, so it cannot block the Doctor himself. */
 AT(s16,a+BLOCK,0x40)=45;AT(s16,a+BLOCK,0x42)=100;AT(s16,a+BLOCK,0x44)=0;
 AT(s16,a+BLOCK,0x46)=integer(AT(float,q,8))+62;AT(s16,a+BLOCK,0x48)=integer(AT(float,q,0xc));AT(s16,a+BLOCK,0x4a)=integer(AT(float,q,0x10));
 FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+BLOCK);
}
void init(u8*a,u8*p,Info*i){
 AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=(flt(1)/flt(16));
 AT(s8,a,3)=-1;AT(s8,a,0x1f)=0;AT(u8,a,0xb6)=255;
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(5));
 Stage(a)=ScriptPos(a)=Frame(a)=MatrixBuffer(a)=0;Last(a)=WasTime(a)=clocktime();Walk(a)=flt(0);PhaseIndex(a)=-1;Guard(a)=0;
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+COLLIDER,a,i->collider);
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+BLOCK,a,i->collider);
}
void destroy(u8*a,u8*p,Info*i){restoreGuard(a,p);FN(void(*)(void*,void*),0x800e0fac)(p,a+COLLIDER);FN(void(*)(void*,void*),0x800e0fac)(p,a+BLOCK);}
void update(u8*a,u8*p,Info*i){
 Frame(a)++;Phase*r=findPhase(p,i);int cut=FN(int(*)(void*),0x80123894)(p);
 if(!r&&!Stage(a)){FN(void(*)(void*),0x800b6490)(a);return;}
 if(r&&!Stage(a)&&!cut&&!AT(u8,p,0x18845)){
  float v[3];u16 yaw;position(i,r,v,&yaw);int idx=r-(Phase*)((u8*)i+i->phasesDelta);
  float dx=v[0]-AT(float,a,0x24),dy=v[1]-AT(float,a,0x28),dz=v[2]-AT(float,a,0x2c);
  u32 t=clocktime(),dt=t>WasTime(a)?t-WasTime(a):WasTime(a)-t;
  if(dt>512||idx!=PhaseIndex(a)){Walk(a)=flt(0);}else{
   float distance=rootf(dx*dx+dy*dy+dz*dz);
   if(distance<flt(25))Walk(a)+=distance*(flt(32)/flt(60));
  }
  AT(float,a,0x24)=v[0];AT(float,a,0x28)=v[1];AT(float,a,0x2c)=v[2];
  int turn=(s16)(yaw-AT(s16,a,0xbe));if(turn>1024)turn=1024;if(turn< -1024)turn=-1024;
  AT(s16,a,0x32)=AT(s16,a,0xbe)+=turn;
  PhaseIndex(a)=idx;WasTime(a)=t;
 }
 if((r&&(r->flags&2))||Stage(a)){u8*d=AT(u8*,p,0x1d2c);for(;d;d=AT(u8*,d,0x12c))if(AT(u16,d,0)==5){
  float x=AT(float,d,0x24)-AT(float,a,0x24),y=AT(float,d,0x28)-AT(float,a,0x28),z=AT(float,d,0x2c)-AT(float,a,0x2c);
  if(x*x+z*z<flt(14400)&&absf(y)<flt(55))AT(s8,d,0x1a7)=20;
 }}
 passGuard(a,p);
 int room=AT(u16,p,0xa4)==0x29?AT(float,a,0x2c)>flt(440)?0:1:0;
 if(!roomLoaded(p,room)&&!Stage(a)){AT(u32,a,0x13c)=0;AT(u32,a,4)&=~1u;return;}
 AT(u32,a,0x13c)=(u32)((u8*)i+i->drawDelta);AT(u32,a,4)|=1;
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(61);AT(float,a,0x44)=AT(float,a,0x2c);
 FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(0),flt(0),flt(0),4);
 FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLLIDER);
 FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+COLLIDER);
 if(Stage(a)){
  int dy=(s16)(AT(s16,a,0x92)-AT(s16,a,0xbe));if(dy>1024)dy=1024;if(dy< -1024)dy=-1024;AT(s16,a,0xbe)+=dy;
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+i->scripts[Script(a)],0,a+0x148)){Stage(a)=ScriptPos(a)=0;}
  return;
 }
 if(FN(int(*)(void*,void*),0x800b8254)(a,p)){Stage(a)=1;ScriptPos(a)=0;Script(a)=variant(r?r->dialogue:'W');return;}
 if(!cut&&r){int script=variant(r->dialogue);AT(u16,a,0x116)=i->first[script];FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(95),0);}
}
void draw(u8*a,u8*p,Info*i){
 u8*mesh=(u8*)i+i->meshDelta;Phase*r=findPhase(p,i);
 int walk=r&&r->n>1&&!Stage(a),base=walk?48:r&&(r->flags&1)&&!Stage(a)?80:0,count=walk?32:48;
 float frame=walk?Walk(a):flt(Frame(a))*(flt(35)/flt(100));int n=integer(frame);float mix=frame-flt(n);int f=base+n%count,g=base+(n+1)%count;
 MatrixBuffer(a)^=1;u8*dst=a+MTX+MatrixBuffer(a)*1280;
 u8*src0=mesh+i->rig+f*480;u8*src1=mesh+i->rig+g*480;
 for(int j=0;j<20;j++)for(int k=0;k<16;k++){
  int row=k&3,col=k>>2,x,y;
  if(row==3)x=y=col==3?65536:0;
  else{int shift=col<3?2:12;x=(int)AT(s16,src0,j*24+col*6+row*2)<<shift;y=(int)AT(s16,src1,j*24+col*6+row*2)<<shift;}
  int z=x+integer(flt(y-x)*mix);AT(u16,dst,j*64+k*2)=z>>16;AT(u16,dst,j*64+32+k*2)=z;
 }
 u8*gfx=AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);
 Gfx**head=(Gfx**)(gfx+0x2b0);
 emit(head,0xdb060030,(u32)dst&0x1fffffff);emit(head,0xdb06002c,(u32)mesh&0x1fffffff);
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->model);
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
