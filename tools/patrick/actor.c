#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct{u32 a,b;}Gfx;
typedef struct{u32 mesh,display,poses,bones,scripts[9],texts[9],banana,music,size,fontList,freeze;u8 collider[44];}Data;
typedef struct{
 u32 phase,tick,anim,frame,script,waiting,timer,buffer,collider;
 u32 camera;u16 setting,bg,flags,mode;float fov,at[3],eye[3],next[3];
 u32 sequence[4],musicChanged,savedBgm,savedEnabled;u16 fontMap,pad;
 float origin[3];u32 owl,enemy,oldUpdate,oldFlags,started;u32 backup[112];float shotAt[3],shotEye[3];
}State;
_Static_assert(sizeof(State)<=0x700-0x1b0,"actor workspace must not overlap matrices");
_Static_assert(sizeof(Data)==152,"native asset layout");
#define S(a) ((State*)((a)+0x1b0))
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+99*16))
#define FONT ((u8*)(0x800a5fe0+0x132cd0+99*2))
INLINE void seq(u32 cmd){FN(void(*)(u32),0x801a9868)(cmd);}
INLINE void cacheclear(void){u8*t=(u8*)0x801fafd4;u32 start=AT(u32,t,4),end=start+AT(u32,t,12);if(AT(s16,t,0x1e)==99){AT(s16,t,0x1e)=-1;AT(u32,t,0x14)=AT(u32,t,8)=start;}if(AT(s16,t,0x2a)==99){AT(s16,t,0x2a)=-1;AT(u32,t,0x20)=end;}FN(void(*)(int,int),0x80190298)(99,0);}
INLINE void musicstart(Data*i,State*s){
 if(s->musicChanged)return;s->savedBgm=AT(u8,(u8*)0x801fc910,4);s->savedEnabled=AT(u8,(u8*)0x801fc910,0)&0x80;
 cacheclear();for(int j=0;j<4;j++)s->sequence[j]=AT(u32,SEQT,j*4);s->fontMap=AT(u16,FONT,0);AT(u16,FONT,0)=i->fontList;
 AT(u32,SEQT,0)=i->music;AT(u32,SEQT,4)=i->size;AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;s->musicChanged=1;seq(0x100100ff);seq(99);
}
INLINE void musicend(State*s){if(!s->musicChanged)return;seq(0x100100ff);FN(void(*)(int),0x8018c354)(99);cacheclear();for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=s->sequence[j];AT(u16,FONT,0)=s->fontMap;s->savedEnabled=s->savedEnabled?6:0;s->musicChanged=0;}
INLINE void cameraend(State*s){if(!s->camera)return;u8*c=(u8*)s->camera;FN(int(*)(void*,int),0x800df888)(c,s->setting);AT(s16,c,0x142)=s->setting;AT(s16,c,0x148)=s->bg;AT(u16,c,0x14c)=s->flags;AT(s16,c,0x144)=s->mode;AT(float,c,0xfc)=s->fov;for(int j=0;j<3;j++){AT(float,c,0x50+4*j)=s->at[j];AT(float,c,0x5c+4*j)=s->eye[j];AT(float,c,0x74+4*j)=s->next[j];}s->camera=0;}
INLINE void camerastart(u8*a,u8*p,State*s){if(s->camera)return;u8*c=AT(u8*,p,0x800+4*AT(u16,p,0x810));s->camera=(u32)c;s->setting=AT(s16,c,0x142);s->bg=AT(s16,c,0x148);s->flags=AT(u16,c,0x14c);s->mode=AT(s16,c,0x144);s->fov=AT(float,c,0xfc);for(int j=0;j<3;j++){s->at[j]=AT(float,c,0x50+j*4);s->eye[j]=AT(float,c,0x5c+j*4);s->next[j]=AT(float,c,0x74+j*4);}FN(int(*)(void*,int),0x800df888)(c,10);}
INLINE void camera(u8*a,State*s){if(!s->camera)return;u8*c=(u8*)s->camera;int role=AT(u16,a,0x1c);AT(s16,c,0x142)=10;AT(s16,c,0x148)=-1;AT(u16,c,0x14c)|=1025;AT(u16,c,0x14a)&=~1u;AT(float,c,0xfc)=flt(55);
 for(int j=0;j<3;j++){float v=s->origin[j]+flt(j==1?(role>=5?100:50):0);AT(float,c,0x50+j*4)=v;float d=flt(j==0?-180:j==1?(role>=5?175:115):220);if((role==1||role==2||role==5)&&j==0)d=flt(180);if(role==2&&j==2)d=flt(-220);AT(float,c,0x5c+j*4)=AT(float,c,0x74+j*4)=s->origin[j]+d;}}
INLINE void sfx(u8*a,int id){FN(void(*)(void*,int),0x800b8c4c)(a,id);}
INLINE int done(int role){return role<5&&(AT(u8,SAVE,0xf59)&(1<<role));}
INLINE void finish(u8*a,u8*p){State*s=S(a);int role=AT(u16,a,0x1c);musicend(s);cameraend(s);FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,6);if(role<5)AT(u8,SAVE,0xf59)|=1<<role;s->phase=9;AT(u32,a,4)&=~1u;}
INLINE void animation(u8*p,u8*a,int skel,u32 address){
 int slot=AT(s8,a,0x1e);if(slot<0||slot>=35)return;u8*obj=AT(u8*,p,0x17d88+12+slot*68+4);u32 old=AT(u32,(u8*)0x801efa00,24);AT(u32,(u8*)0x801efa00,24)=(u32)obj&0x1fffffff;FN(void(*)(void*,void*),0x801378e0)(a+skel,(void*)address);AT(u32,(u8*)0x801efa00,24)=old;
}
INLINE void enemyrestore(State*s){if(!s->enemy||!s->oldUpdate)return;u8*e=(u8*)s->enemy;for(int j=0;j<103;j++)AT(u32,e,0x144+j*4)=s->backup[j];for(int j=0;j<3;j++){AT(u32,e,0x24+j*4)=s->backup[104+j];AT(u32,e,0x58+j*4)=s->backup[107+j];}AT(u32,e,4)=s->oldFlags;AT(u32,e,0x138)=s->oldUpdate;s->oldUpdate=0;}
INLINE void owlend(u8*a,u8*p,State*s,int role){if(s->owl){FN(void(*)(void*),0x800b670c)((void*)s->owl);s->owl=0;}enemyrestore(s);cameraend(s);FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,6);AT(u8,SAVE,0xf5a)|=role==5?4:8;s->phase=9;}
INLINE void owlupdate(u8*a,u8*p,Data*i,State*s,int role){
 if(s->phase==9)return;if(AT(u8,SAVE,0xf5a)&(role==5?12:8)){s->phase=9;return;}
 u8*player=AT(u8*,p,0x1ccc);
 if(role==6&&!s->enemy){for(int cat=0;cat<12;cat++)for(u8*q=AT(u8*,p,0x1cb4+cat*12);q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x65){s->enemy=(u32)q;break;}}
 if(role==6&&s->phase==0){u8*e=(u8*)s->enemy;if(!e||AT(void*,e,0x130)||AT(u16,p,0x810)||AT(u32,p,0x1681c)||s->tick<100||AT(u8,e,0x2b0)!=0||AT(float,e,0x5c)<flt(5)/flt(100))return;
  /* Wait for the native combined jelly update, rather than the opening frog. */
  u8*entry=AT(u8*,e,0x140);u8*ram=entry?AT(u8*,entry,16):0;u32 native=AT(u32,e,0x138);if(!ram||native==(u32)ram)return;
  /* The opening frog keeps actor.scale.y=.075 as well; only the unified jelly
     uses a draw callback different from the profile's initial frog draw. */
  u32 profile=AT(u32,entry,20)-AT(u32,entry,8);if(AT(u32,e,0x13c)==AT(u32,ram,profile+28))return;
 }
 if(!s->owl){s->owl=(u32)FN(void*(*)(void*,void*,int,float,float,float,int,int,int,int),0x800ba9e4)(p+0x1ca0,p,0xaf,s->origin[0],s->origin[1],s->origin[2],0,0,0,(s16)0xf27f);if(!s->owl)return;}
 u8*o=(u8*)s->owl;if(AT(void*,o,0x130))return;AT(u32,o,0x138)=(u32)((u8*)i+i->freeze);AT(u32,o,4)|=1u<<20;
 if(!s->started){s->started=1;AT(float,o,0x58)=AT(float,o,0x5c)=AT(float,o,0x60)=flt(role==6?12:25)/flt(1000);if(role==6){AT(void*,o,0x3d4)=o+0x190;animation(p,o,0x190,0x06001adc);} }
 if(role==6&&s->phase==1)AT(s16,o,0xbe)=-0x1c00;
 if(role==5){AT(s16,o,0xbe)=AT(s16,o,0x92);AT(s16,o,0x3e0)=s->tick%90<3?1:0;}
 if(s->phase==0){float dx=AT(float,player,0x24)-s->origin[0],dz=AT(float,player,0x2c)-s->origin[2];if(role==5&&dx*dx+dz*dz>flt(380*380))return;if(AT(u32,p,0x1681c)||AT(u16,p,0x810))return;
  if(role==6){u8*e=(u8*)s->enemy;s->oldUpdate=AT(u32,e,0x138);s->oldFlags=AT(u32,e,4);for(int j=0;j<103;j++)s->backup[j]=AT(u32,e,0x144+j*4);for(int j=0;j<3;j++){s->backup[104+j]=AT(u32,e,0x24+j*4);s->backup[107+j]=AT(u32,e,0x58+j*4);}AT(u32,e,0x138)=(u32)((u8*)i+i->freeze);AT(u32,e,4)|=1u<<20;}
  camerastart(a,p,s);FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,7);FN(void(*)(void*,int,void*),0x80151df4)(p,i->texts[role==5?7:8],o);s->phase=1;s->timer=0;
 }
 camera(a,s);
 if(s->phase==1){
  u8*c=(u8*)s->camera;
  for(int j=0;j<3;j++){float v=AT(float,o,0x3c+j*4);if(s->timer<2||absf(v-AT(float,o,0x24+j*4))>flt(300))v=AT(float,o,0x24+j*4)+flt(j==1?30:0);s->shotAt[j]=v;AT(float,c,0x50+4*j)=v;float eye=AT(float,o,0x24+j*4)+flt(j==0?(role==5?180:-180):j==1?0:220);if(j==1)eye=v+flt(45);s->shotEye[j]=eye;AT(float,c,0x5c+4*j)=AT(float,c,0x74+4*j)=eye;}
 }
 if(s->phase==1){s->timer++;if(FN(int(*)(void*),0x801529dc)(p+0x4908)==5&&(AT(u16,p,0x20)&0x8000)){FN(void(*)(void*),0x80147cc4)(p);s->phase=2;s->timer=0;AT(void*,o,0x3d4)=o+0x190;animation(p,o,0x190,0x06001adc);sfx(o,0x3926);
   if(role==6){u8*e=(u8*)s->enemy;animation(p,e,0x144,0x0600f990);AT(float,e,0x24)=flt(1338);AT(float,e,0x28)=flt(-510);AT(float,e,0x2c)=flt(-2492);sfx(e,0x38d4);}
  }
 }
 if(s->phase!=2)return;s->timer++;u32 t=s->timer;
 if(role==5){AT(float,o,0x28)+=flt(5);AT(float,o,0x2c)-=flt(10);if(t%12==1)sfx(o,0x3926);if(t>65)owlend(a,p,s,role);return;}
 u8*e=(u8*)s->enemy;
 u8*c=(u8*)s->camera;float blend=t<24?flt(t)/flt(24):flt(1);
 float focus[3]={flt(1338),flt(-530),flt(-2492)},eye[3]={flt(1120),flt(-450),flt(-2230)};
 for(int j=0;j<3;j++){float prev=s->shotAt[j];AT(float,c,0x50+4*j)=prev+(focus[j]-prev)*blend;prev=s->shotEye[j];AT(float,c,0x5c+4*j)=AT(float,c,0x74+4*j)=prev+(eye[j]-prev)*blend;}
 if(t<24){float v=flt(t)/flt(24);AT(float,o,0x24)=s->origin[0]+(flt(1338)-s->origin[0])*v;AT(float,o,0x28)=s->origin[1]+(flt(-550)-s->origin[1])*v;AT(float,o,0x2c)=s->origin[2]+(flt(-2492)-s->origin[2])*v;}
 else if(t<168){int q=(t-24)%24,cycle=(t-24)/24,side=cycle%4,impact=cycle%3==2?9:2,kick=q>=impact&&q<impact+4?impact+4-q:0;
  if(t==24){AT(void*,o,0x3d4)=o+0x2d0;animation(p,o,0x2d0,0x0600cdb0);}
  if(q==0)animation(p,e,0x144,cycle%3==0?0x06003f28:cycle%3==1?0x0600347c:0x060070c4);
  if(q==impact){sfx(e,cycle%3==0?0x3966:0x3961);sfx(o,0x3926);}AT(float,e,0x58)=AT(float,e,0x60)=flt(15)/flt(100)+flt(kick)/flt(100);AT(float,e,0x5c)=flt(75)/flt(1000)-flt(kick)/flt(500);AT(s16,e,0x2d0)=side*0x4000;AT(float,e,0x2d4)=flt(side==1?-50:side==3?50:0);AT(float,e,0x2d8)=flt(-35);AT(float,e,0x2dc)=flt(side==0?-50:side==2?50:0);AT(s16,o,0xbe)=side*0x4000+0x8000;AT(float,o,0x24)=flt(1338+(kick?(side==1?18:side==3?-18:0):0));AT(float,o,0x28)=flt(-550);AT(float,o,0x2c)=flt(-2492+(kick?(side==0?18:side==2?-18:0):0));AT(s16,o,0xc0)=(q&1?1:-1)*q*900;
  u8*c=(u8*)s->camera;if(kick){AT(float,c,0x60)+=flt((q&1)?3:-3);AT(float,c,0x78)=AT(float,c,0x60);}
 }else{u32 q=t-168;if(q==0){sfx(e,0x38bb);AT(void*,o,0x3d4)=o+0x190;animation(p,o,0x190,0x06001adc);}AT(float,o,0x24)=flt(1338)-flt(q)*flt(9);float yy=flt(-550)+flt(q)*flt(10)-flt(q*q)/flt(2);AT(float,o,0x28)=yy<flt(-680)?flt(-680):yy;AT(float,o,0x2c)=flt(-2492)+flt(q)*flt(5);AT(s16,o,0xbc)=q*1800;if(q>38){struct{float pos[3],velocity[3],accel[3];s16 scale,step;u32 prim,env;int life;}fx;for(int j=0;j<3;j++){fx.pos[j]=AT(float,o,0x24+4*j);fx.velocity[j]=flt(j==1?1:0);fx.accel[j]=flt(0);}fx.scale=120;fx.step=15;fx.prim=0xd0d0e0ff;fx.env=0x483058ff;fx.life=16;FN(void(*)(void*,int,int,void*),0x800b09f4)(p,0x20,128,&fx);owlend(a,p,s,role);}}
}

void init(u8*a,u8*p,Data*i){State*s=S(a);u32*q=(u32*)s;for(int j=0;j<sizeof(*s)/4;j++)q[j]=0;int role=AT(u16,a,0x1c);AT(u32,a,4)=0x100019;AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);
 if(role>=5||role==2||role==4)AT(u32,a,4)&=~1u;
 if(done(role)){FN(void(*)(void*),0x800b670c)(a);return;}for(int j=0;j<3;j++)s->origin[j]=AT(float,a,0x24+j*4);
 if(role<4){FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(20));FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+0x150,a,i->collider);s->collider=1;}
}
void destroy(u8*a,u8*p,Data*i){State*s=S(a);musicend(s);cameraend(s);if(s->phase>=1&&s->phase<9)FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,6);if(s->collider)FN(void(*)(void*,void*),0x800e0fac)(p,a+0x150);if(s->owl)FN(void(*)(void*),0x800b670c)((void*)s->owl);enemyrestore(s);}
void freeze(u8*a,u8*p,Data*i){/* Native owl/boss wrapper; animation uses that actor's object dependency. */if(AT(u16,a,0)==0xaf){void*sk=AT(void*,a,0x3d4);if(sk)FN(int(*)(void*),0x80137070)(sk);}else if(AT(u16,a,0)==0x65)FN(int(*)(void*),0x80137070)(a+0x144);}
void update(u8*a,u8*p,Data*i){State*s=S(a);s->tick++;int role=AT(u16,a,0x1c);u8*player=AT(u8*,p,0x1ccc);if(!player)return;
 if(role==7)return;
 if(role>=5){owlupdate(a,p,i,s,role);return;}
 if(s->phase==9){if(s->savedEnabled&&!--s->savedEnabled){seq(0x4000007f);seq(s->savedBgm|0x8000);}return;}
 if(role==2){if(AT(u32,p,0x1e68)&(1u<<27))AT(u8,SAVE,0xf5a)|=1;if(!(AT(u8,SAVE,0xf5a)&1))return;AT(u32,a,4)|=1;}
 if(role==4){if(!(AT(u8,SAVE,0xf2f)&0x80))return;if(s->phase==0){for(int j=0;j<3;j++){float v=AT(float,player,0x24+j*4)+flt(j==0?90:0);AT(float,a,0x24+j*4)=s->origin[j]=v;}s->started=1;}if(s->phase==0&&(AT(u32,p,0x1681c)||AT(u32,SAVE,8)))return;}
 s->frame++;s->anim=s->phase==1?2:0;
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(55);AT(float,a,0x44)=AT(float,a,0x2c);
 if(s->phase==0){
  int accepted=role==4?s->tick>90:FN(int(*)(void*,void*),0x800b8254)(a,p);
  if(accepted){s->phase=1;s->script=0;s->waiting=role!=4&&AT(u8,SAVE,0x20)!=2;
   /* Latch ownership before the native gift changes the inventory. Offering an
      already-owned arrow skips its textbox, so that path must skip its wait. */
   if(role==2)s->started=AT(u8,SAVE,0x73)==3;
   if(!s->waiting){camerastart(a,p,s);musicstart(i,s);if(role==4)FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,7);} }
  else if(AT(u8,SAVE,0x3f42)==2){AT(u16,a,0x116)=i->texts[AT(u8,SAVE,0x20)==2?(role==2?3:role==3?5:role+1):0];FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(130),0);}
 }
 if(s->phase==1){
  int idx=s->waiting?0:role==2?(s->started?4:3):role==3?5:role==4?6:role+1;
  if(!s->waiting){
   /* The reward must use the native get-item camera and acceptance. */
   if(role==2&&s->script>=5)cameraend(s);else camera(a,s);
  }
  s16 turn=AT(s16,a,0x92)-AT(s16,a,0xbe);if(turn>1024)turn=1024;if(turn<-1024)turn=-1024;AT(s16,a,0xbe)+=turn;
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+i->scripts[idx],0,&s->script)){
   if(s->waiting){s->phase=s->script=0;return;}
   if(role==2)AT(u8,SAVE,0xf5a)|=2;
   if(role==4){finish(a,p);return;}
   s->phase=2;s->timer=0;s->anim=1;s->frame=0;camerastart(a,p,s);FN(int(*)(void*,void*,int),0x800b6fd8)(p,a,7);
  }
 }
 if(s->phase==2){s->timer++;camera(a,s);s->anim=1;
  if(role==0||role==2){if(role==0&&s->timer>23){AT(float,a,0x24)-=flt(8);AT(s16,a,0xbe)=-16384;}else{AT(float,a,0x2c)-=flt(8);AT(s16,a,0xbe)=-32768;}if(!(s->timer%8))sfx(a,0x800);if(s->timer>65)finish(a,p);}
  else if(role==1){
   if(s->timer<12){AT(float,a,0x2c)-=flt(3);s->anim=1;}
   else{u32 t=s->timer-12;s->anim=3;AT(float,a,0x24)=s->origin[0]+flt(t)*flt(11);AT(float,a,0x28)=s->origin[1]+flt(t)*flt(8)-flt(t*t)/flt(2);AT(float,a,0x2c)=s->origin[2]-flt(t)*flt(2);AT(s16,a,0xbc)=t*1200;AT(s16,a,0xc0)=t*600;if(t==1)sfx(a,0x681d);if(t==29){sfx(a,0x28c5);struct{float pos[3];u8 type,color;s16 scale;u32 prim,env;}fx;fx.pos[0]=AT(float,a,0x24);fx.pos[1]=flt(-120);fx.pos[2]=AT(float,a,0x2c);fx.type=1;fx.color=0;fx.scale=600;fx.prim=fx.env=0;FN(void(*)(void*,int,int,void*),0x800b09f4)(p,0xa,128,&fx);}if(t>42)finish(a,p);}
  }else if(role==3){u32 t=s->timer;s->anim=4;AT(s16,a,0xbe)=-16384;AT(float,a,0x24)=s->origin[0]-flt(t)*flt(7);AT(float,a,0x28)=s->origin[1]+flt(t)*flt(10)-flt(t*t)/flt(2);if(t==18)sfx(a,0x681d);if(t>45)finish(a,p);}
 }
 if(s->collider&&s->phase<2){FN(void(*)(void*,void*),0x800e7bb8)(a,a+0x150);FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+0x150);}
}
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
void draw(u8*a,u8*p,Data*i){State*s=S(a);int role=AT(u16,a,0x1c);if(s->phase==9||role>=5&&role!=7)return;if(role==2&&(!(AT(u8,SAVE,0xf5a)&1)||AT(u32,p,0x1681c)&&AT(u16,p,0x16810)==0x2c))return;if(role==4&&(!(AT(u8,SAVE,0xf2f)&0x80)||!s->started))return;if(role==7&&(AT(u8,SAVE,0xf59)&2))return;
 u8*mesh=(u8*)i+i->mesh;u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);emit(head,0xdb06002c,(u32)mesh&0x1fffffff);
 if(role==7){FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->banana);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));return;}
 u32 mode=s->anim,f=mode*32+(s->frame/(mode==1?1:2))%32;s->buffer^=1;u8*dst=a+0x700+s->buffer*i->bones*64;s16*src=(s16*)(mesh+i->poses+f*i->bones*24);
 for(int j=0;j<i->bones;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){int k=col*4+row,v=row==3?(col==3?65536:0):(int)src[j*12+col*3+row]*(col<3?4:4096);AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;}
 emit(head,0xdb060030,(u32)dst&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
}
