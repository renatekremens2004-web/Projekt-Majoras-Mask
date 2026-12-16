#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct{u32 mesh,display,rig,pool,bones,start[5],frames[5],music,size,fontList,vrom,vsize,trom,tsize,vrom2,vsize2,heartRom,heartBytes;u8 collider[44];u32 victory,victorySize;
#ifdef SPIDER_BROOD
 u32 broodRom,broodBytes,broodDL[4],updateEntry,drawEntry;
#endif
}Data;
typedef struct{int phase,tick,anim,animTick,hp,hurt,mode,timer,buffer,audio,oldCut;u32 sequence[4];u16 font,pad;float vx,vz;u8*mesh;u8*poses;u8*vertices;u8*textures;int loaded;u8*vertices2;int cooldown,attacks,damage,retreats,blocked,pressured,burst;float ex,ez;
#ifdef SPIDER_BROOD
 int brood,hatched,living,peak,kills,bites;
#endif
}State;
typedef struct{u32 a,b;}Gfx;
#define S(a) ((State*)((a)+0x1a0))
#define COLL 0x150
#define MAT 0x300
#define BITE 0x250
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+99*16))
#define FONT ((u8*)(0x800a5fe0+0x132cd0+99*2))
INLINE void seq(u32 c){FN(void(*)(u32),0x801a9868)(c);}
INLINE void sound(u8*a,int id){FN(void(*)(void*,int),0x800b8c4c)(a,id);}
INLINE void cacheclear(void){u8*t=(u8*)0x801fafd4;u32 start=AT(u32,t,4),end=start+AT(u32,t,12);if(AT(s16,t,0x1e)==99){AT(s16,t,0x1e)=-1;AT(u32,t,0x14)=AT(u32,t,8)=start;}if(AT(s16,t,0x2a)==99){AT(s16,t,0x2a)=-1;AT(u32,t,0x20)=end;}FN(void(*)(int,int),0x80190298)(99,0);}
INLINE void playtrack(Data*i,State*s,int victory){
 if(s->audio)return;cacheclear();for(int j=0;j<4;j++)s->sequence[j]=AT(u32,SEQT,j*4);s->font=AT(u16,FONT,0);AT(u16,FONT,0)=i->fontList;
 AT(u32,SEQT,0)=victory?i->victory:i->music;AT(u32,SEQT,4)=victory?i->victorySize:i->size;AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;s->audio=1;seq(0x100100ff);seq(99);
}
INLINE void musicend(State*s){if(!s->audio)return;seq(0x100100ff);FN(void(*)(int),0x8018c354)(99);cacheclear();for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=s->sequence[j];AT(u16,FONT,0)=s->font;s->audio=0;}
INLINE void quiet(State*s){FN(void(*)(int),0x801a4e1c)(1);seq(0x130000ff);seq(0x140000ff);if(!s->audio)seq(0x100000ff);}
INLINE s16 yaw(float x,float z){float ax=absf(x),az=absf(z);int q=ax+az>flt(0)?integer(flt(16384)*ax/(ax+az)):0;int r=z<flt(0)?32768-q:q;return x<flt(0)?-r:r;}
INLINE void turn(u8*a,s16 target){s16 d=target-AT(s16,a,0xbe);if(d>1300)d=1300;if(d<-1300)d=-1300;AT(s16,a,0xbe)+=d;AT(s16,a,0x32)=AT(s16,a,0xbe);}
INLINE void ground(u8*a,u8*p){AT(float,a,0x68)-=flt(2);if(AT(float,a,0x68)<flt(-14))AT(float,a,0x68)=flt(-14);AT(float,a,0x28)+=AT(float,a,0x68);FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(60),flt(80),flt(160),5);}
INLINE void anim(State*s,int n){if(s->anim!=n){s->anim=n;s->animTick=0;}}
INLINE void fastturn(u8*a,s16 target){s16 d=target-AT(s16,a,0xbe);if(d>3000)d=3000;if(d<-3000)d=-3000;AT(s16,a,0xbe)+=d;AT(s16,a,0x32)=AT(s16,a,0xbe);}
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
#ifdef SPIDER_BROOD
#include "brood.h"
#define ENCOUNTER_HP 60
#else
#define ENCOUNTER_HP 48
#endif
#ifndef BROOD_CODE_ONLY
void init(u8*a,u8*p,Data*i){State*s=S(a);for(unsigned j=0;j<sizeof(*s)/4;j++)((u32*)s)[j]=0;s->hp=ENCOUNTER_HP;s->oldCut=AT(u8,(u8*)0x801cefe0,0);s->phase=0;
 AT(u32,a,4)=0x30;AT(u8,a,0x1f)=3;AT(u8,a,0xb7)=255;AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(16);AT(s16,a,0xbe)=AT(s16,a,0x32)=5461;AT(s16,a,0xbc)=16384;
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(95));FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+COLL,a,i->collider);
 AT(u8,a,COLL+0x10)=0;AT(u8,a,COLL+0x11)=9;AT(u32,a,COLL+0x18)=0xf7cfffff;AT(u8,a,COLL+0x1d)=16;AT(u32,a,COLL+0x20)=0x01883fba;AT(u8,a,COLL+0x2d)=1;
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+BITE,a,i->collider);AT(u8,a,BITE+0x10)=0x11;AT(u8,a,BITE+0x11)=0;AT(u8,a,BITE+0x12)=0;AT(u8,a,BITE+0x13)=0;AT(u32,a,BITE+0x18)=0xf7cfffff;AT(u8,a,BITE+0x1d)=16;AT(u8,a,BITE+0x2d)=1;AT(s16,a,BITE+0x40)=100;AT(s16,a,BITE+0x42)=110;quiet(s);
 u8 flags=AT(u8,SAVE,0xf5b);if(flags&8){s->phase=9;AT(float,a,0x24)=flt(668);AT(float,a,0x28)=flt(-65);AT(float,a,0x2c)=flt(1420);return;}
 u32 seed=AT(u32,p,0x18840)*1664525u+AT(u16,SAVE,0xc)*1013904223u+AT(u32,SAVE,0x18)*69069u;seed^=seed>>16;seed*=0x7feb352d;seed^=seed>>15;
 int count=flags&7;if(count==7||seed%12==0){s->phase=8;AT(u8,SAVE,0xf5b)=(flags&0xf8)|7;AT(u32,a,4)|=1;}else AT(u8,SAVE,0xf5b)=(flags&0xf8)|(count+1);
}
INLINE void release(State*s){
 if(s->mesh)FN(void(*)(void*),0x80102ae0)(s->mesh);if(s->poses)FN(void(*)(void*),0x80102ae0)(s->poses);if(s->vertices)FN(void(*)(void*),0x80102ae0)(s->vertices);if(s->vertices2)FN(void(*)(void*),0x80102ae0)(s->vertices2);if(s->textures)FN(void(*)(void*),0x80102ae0)(s->textures);
 s->mesh=s->poses=s->vertices=s->vertices2=s->textures=0;
}
INLINE void retreat(u8*a,u8*pl,State*s){
 float x=AT(float,a,0x24),z=AT(float,a,0x2c),rx=x,rz=z,n=rootf(rx*rx+rz*rz);if(n<flt(1))n=flt(1);rx/=n;rz/=n;
 float ex=x-AT(float,pl,0x24),ez=z-AT(float,pl,0x2c);n=rootf(ex*ex+ez*ez);if(n<flt(1))n=flt(1);ex/=n;ez/=n;
 int side=(s->retreats++&1)?1:-1;
 if(ex*rx+ez*rz<flt(1)/flt(4)){ex=rz*flt(side)+rx*flt(3)/flt(5);ez=-rx*flt(side)+rz*flt(3)/flt(5);}else{float ox=ex;ex+=ez*flt(side)/flt(3);ez-=ox*flt(side)/flt(3);}
 n=rootf(ex*ex+ez*ez);s->ex=ex/n;s->ez=ez/n;s->phase=5;s->mode=s->timer=s->blocked=s->pressured=s->damage=s->attacks=0;anim(s,1);s->animTick=0;sound(a,0x388d);
}
// Native soft-sprite parameters contain values only. No particle retains a
// pointer to the actor, its matrices, the model bank or the pending reward.
typedef struct {float pos[3],v[3],acc[3];s16 scale,step;u32 prim,env;int life;} DeathFlame;
typedef struct {float pos[3],v[3],acc[3];u32 prim,env;s16 alpha,scale;int life;s16 spin,yaw;u8 mode;} Mote;
_Static_assert(sizeof(DeathFlame)==52 && sizeof(Mote)==60,"EffectSs ABI");
_Static_assert(0x1a0+sizeof(State)<=BITE,"state would overlap bite collider");
// Queue on the update after spawning the first flame. It starts behind the body.
// Keep visual effects, model retirement and reward independent of music onset.
enum { BURN=22, CUE=23, LAST=61, SPARKS=65, REWARD=73, CLAIM=104 };
INLINE void dissolve(u8*p,u8*a,int t){
 // Two opposite spirals close around the thorax, with a final outward spray.
 int radius=t<32?104:(t<LAST?(LAST-t)*3:0);
 int count=t==LAST?12:t>=SPARKS?1:2;
 for(int k=0;k<count;k++){
  int angle=t*0x29b1+k*(t==LAST?5461:32768);
  float sn=flt(16384)-absf(flt((s16)angle));
  float cs=flt(16384)-absf(flt((s16)(angle+16384)));
  float len=rootf(sn*sn+cs*cs);sn/=len;cs/=len;
  union{DeathFlame f;Mote m;} e;
  e.f.pos[0]=AT(float,a,0x24)+sn*flt(t>=SPARKS?26:radius);
  e.f.pos[1]=AT(float,a,0x28)+flt(15+(t*11+k*13)%37);
  e.f.pos[2]=AT(float,a,0x2c)+cs*flt(t>=SPARKS?26:radius);
  e.f.v[0]=sn*flt(t==LAST?6:1);e.f.v[1]=flt(2+(k%4));e.f.v[2]=cs*flt(t==LAST?6:1);
  e.f.acc[0]=e.f.acc[2]=flt(0);e.f.acc[1]=-flt(1)/flt(12);
  if(t<LAST&&k==0){
   e.f.scale=240+(t-BURN)*4;e.f.step=-9;e.f.prim=0xffefb4ff;e.f.env=0xc330ffff;e.f.life=16;
   FN(void(*)(void*,int,int,void*),0x800b09f4)(p,0x20,128,&e);
  }else{
   e.m.prim=0xfffce4ff;e.m.env=t<LAST?0xba66ffff:0xffae29ff;e.m.alpha=-20;
   e.m.scale=t==LAST?1800:1050;e.m.life=19;e.m.spin=0x1000;e.m.yaw=angle;e.m.mode=1;
   FN(void(*)(void*,int,int,void*),0x800b09f4)(p,1,128,&e);
  }
 }
}
void destroy(u8*a,u8*p,Data*i){State*s=S(a);musicend(s);release(s);FN(void(*)(int),0x801a4e1c)(s->oldCut);FN(void(*)(void*,void*),0x800e0fac)(p,a+COLL);FN(void(*)(void*,void*),0x800e0fac)(p,a+BITE);}
void update(u8*a,u8*p,Data*i){State*s=S(a);s->tick++;s->animTick++;if(s->tick%20==1)quiet(s);if(s->phase==0||s->phase==7)return;
 if(s->phase==10){if(++s->timer>=3){release(s);if(s->mode==2)s->phase=7;else{s->phase=9;AT(float,a,0x28)+=flt(20);}}return;}
 if(s->phase==9){if(AT(u8,p,0x18875)!=0)return;
  if(FN(int(*)(void*,int),0x800b5cdc)(p,31)){if(s->mesh){s->phase=10;s->timer=0;s->mode=2;}else s->phase=7;return;}
  if(!s->mesh){u32 largest,free,allocated;FN(void(*)(u32*,u32*,u32*),0x80102b60)(&largest,&free,&allocated);if(largest<i->heartBytes+64)return;s->mesh=FN(u8*(*)(u32),0x80102a60)(i->heartBytes);if(!s->mesh)return;FN(void(*)(void*,u32,u32),0x80080ce0)(s->mesh,i->heartRom,i->heartBytes);}
  AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(2)/flt(5);AT(s16,a,0xbc)=0;AT(void*,a,0xc8)=0;AT(s16,a,0xbe)+=0x400;AT(s16,a,0x32)=0;AT(u32,a,4)&=~5u;
  if(s->audio){
   if(s->animTick<CLAIM){
    if(s->animTick%6==0)dissolve(p,a,s->animTick);
    return;
   }
   musicend(s);
  }
  if(AT(void*,a,0x120)){FN(void(*)(void*,int),0x800b5d20)(p,31);s->phase=10;s->mode=2;s->timer=0;return;}
  FN(int(*)(void*,void*,int,float,float),0x800b87a0)(a,p,0x0d,flt(35),flt(80));return;
 }

 if(s->phase==8){if(AT(u8,p,0x18875)!=0)return;
  for(int cat=0;cat<12;cat++)for(u8*q=AT(u8*,p,0x1cb4+cat*12);q;){u8*next=AT(u8*,q,0x12c);int id=AT(u16,q,0);if(q!=a&&!AT(void*,q,0x130)&&(cat==5||id==0x5b||id==0x5f||id==0x112||id==0x11b))FN(void(*)(void*),0x800b6490)(q);q=next;}
  if(s->tick<10)return;u32 largest,free,allocated;FN(void(*)(u32*,u32*,u32*),0x80102b60)(&largest,&free,&allocated);
  if(!s->mesh&&largest>=i->rig+64){s->mesh=FN(u8*(*)(u32),0x80102a60)(i->rig);if(s->mesh)FN(void(*)(void*,u32,u32),0x80080ce0)(s->mesh,i->mesh,i->rig);}
  FN(void(*)(u32*,u32*,u32*),0x80102b60)(&largest,&free,&allocated);
  if(!s->poses&&largest>=i->pool+64)s->poses=FN(u8*(*)(u32),0x80102a60)(i->pool);
  FN(void(*)(u32*,u32*,u32*),0x80102b60)(&largest,&free,&allocated);
  if(!s->vertices&&largest>=i->vsize+64){s->vertices=FN(u8*(*)(u32),0x80102a60)(i->vsize);if(s->vertices)FN(void(*)(void*,u32,u32),0x80080ce0)(s->vertices,i->vrom,i->vsize);}
  FN(void(*)(u32*,u32*,u32*),0x80102b60)(&largest,&free,&allocated);
  if(!s->textures&&largest>=i->tsize+64){s->textures=FN(u8*(*)(u32),0x80102a60)(i->tsize);if(s->textures)FN(void(*)(void*,u32,u32),0x80080ce0)(s->textures,i->trom,i->tsize);}
  FN(void(*)(u32*,u32*,u32*),0x80102b60)(&largest,&free,&allocated);
  if(!s->vertices2&&largest>=i->vsize2+64){s->vertices2=FN(u8*(*)(u32),0x80102a60)(i->vsize2);if(s->vertices2)FN(void(*)(void*,u32,u32),0x80080ce0)(s->vertices2,i->vrom2,i->vsize2);}
  if(s->mesh&&s->poses&&s->vertices&&s->textures&&s->vertices2){s->loaded=-1;s->phase=1;}
  return;
 }u8*pl=AT(u8*,p,0x1ccc);
 float dx=AT(float,pl,0x24)-AT(float,a,0x24),dz=AT(float,pl,0x2c)-AT(float,a,0x2c),dist=dx*dx+dz*dz;
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(s->anim==2?140:90);AT(float,a,0x44)=AT(float,a,0x2c);
 if(s->phase==1){if(dist<flt(600*600)){s->phase=2;s->timer=0;anim(s,1);playtrack(i,s,0);sound(a,0x39c2);}return;}
 if(s->phase==2){int t=++s->timer;AT(float,a,0x28)=flt(170)-flt(255)*flt(t*t)/flt(18*18);if(t>12){int q=t-12;if(q>6)q=6;AT(s16,a,0xbc)=16384-16384*q/6;AT(float,a,0x24)=flt(608)+flt(q)*flt(10);AT(float,a,0x2c)=flt(1330)+flt(q)*flt(15);}if(t%3==0)sound(a,0x388c);
  if(t>=18){AT(s16,a,0xbc)=0;AT(float,a,0x28)=flt(-85);s->phase=3;s->timer=0;AT(u32,a,4)|=5;sound(a,0x39e9);}return;}
#ifdef SPIDER_PRE_VICTORY
 // Legacy full install (build.py) has no victory resource in the actor data.
 if(s->phase==6){
  if(s->animTick>=(int)i->frames[4]){
   musicend(s);s->phase=10;s->mode=s->timer=0;AT(void*,a,0xc8)=0;AT(u32,a,4)&=~5u;
  }
  return;
 }
#else
 if(s->phase==6){
  int t=s->animTick;
  // 0x28D5 has a long descending chord. Keep only the spider death
  // cry and a short native extinction effect ahead of the first attack.
  if(t==14){musicend(s);sound(a,0x3878);}
  if(t==CUE)playtrack(i,s,1);
  if((t>=BURN&&t<LAST&&!(t&1))||t==LAST||(t>=SPARKS&&t<CLAIM&&t%5==0))dissolve(p,a,t);
  if(t>=32&&t<LAST){
   // Ease to zero while sinking the carapace. Last pose is clamped in draw().
   float q=flt(LAST-t)/flt(LAST-32);
   float scale=q*q*(flt(3)-flt(2)*q)/flt(16);
   AT(float,a,0x58)=AT(float,a,0x60)=scale;
   AT(float,a,0x5c)=scale*(flt(2)+q)/flt(3);
  }
  if(t==LAST){AT(void*,a,0xc8)=0;AT(u32,a,4)&=~5u;}
  // draw() stops at LAST. Drain three whole updates before freeing all five blocks.
  if(t==LAST+3)release(s);
  if(t==REWARD){s->phase=9;AT(float,a,0x28)+=flt(20);}
  return;
 }
#endif
 if(s->hurt)s->hurt--;if(s->cooldown)s->cooldown--;
 if(AT(u8,a,COLL+0x11)&2){AT(u8,a,COLL+0x11)&=~2;AT(u8,a,COLL+0x2e)&=~2;if(!s->hurt){u8*hit=AT(u8*,a,COLL+0x3c);u32 flags=hit?AT(u32,hit,0):0;int damage=flags&0x20000000?4:flags&0x00003828?3:2;s->hp-=damage;s->damage+=damage;if(s->phase==5&&s->mode)s->pressured=1;s->hurt=12;AT(u16,a,0x11a)=0x5f0c;AT(u8,a,0x11c)=12;if(s->hp<=0){
   // Fade the boss track under the death cry, without stacking the hit cry.
   seq(0x100500ff);
   AT(u8,SAVE,0xf5b)|=8;s->phase=6;anim(s,4);AT(u32,a,4)&=~5u;sound(a,0x3885);return;
  }
  sound(a,0x386b);
 }}
#ifdef SPIDER_BROOD
 if(!s->brood&&s->hp<=36){
  // The RSP reads only the two joint palettes, never this CPU pose bank.
  FN(void(*)(void*,u32,u32),0x80080ce0)(s->poses+BROOD_BANK,i->broodRom,i->broodBytes);
  FN(void(*)(void*,u32),0x8008f410)(s->poses+BROOD_BANK+BROOD_TEXT,i->broodBytes-BROOD_TEXT);
  s->phase=BROOD;s->timer=0;
 }
 if(s->phase==BROOD){
  FN(void(*)(void*,void*,void*),s->poses+BROOD_BANK+i->updateEntry)(a,p,i);
  return;
 }
#endif
 if((s->phase==3||s->phase==4)&&!s->cooldown&&(s->damage>=18||s->attacks>=4))retreat(a,pl,s);
 if(s->phase==3){
  if(dist<flt(230*230)&&absf(AT(float,pl,0x28)-AT(float,a,0x28))<flt(130)){s->phase=4;s->mode=0;s->timer=0;anim(s,2);float n=rootf(dist);if(n<flt(1))n=flt(1);s->vx=dx/n;s->vz=dz/n;turn(a,yaw(dx,dz));sound(a,0x388d);}
  else{anim(s,1);turn(a,yaw(dx,dz));float n=rootf(dist);if(n>flt(1)){float x=AT(float,a,0x24),y=AT(float,a,0x28),z=AT(float,a,0x2c);AT(float,a,0x24)+=dx/n*flt(s->burst?18:12);AT(float,a,0x2c)+=dz/n*flt(s->burst?18:12);ground(a,p);if(absf(AT(float,a,0x28)-y)>flt(65)){AT(float,a,0x24)=x;AT(float,a,0x28)=y;AT(float,a,0x2c)=z;}}}
 }else if(s->phase==4){s->timer++;
  if(!s->mode&&s->timer>=(int)i->frames[2]){s->mode=1;s->timer=0;anim(s,3);sound(a,0x39c2);}
  if(s->mode==1){if(s->timer<9&&dist>flt(170*170)){AT(float,a,0x24)+=s->vx*flt(15);AT(float,a,0x2c)+=s->vz*flt(15);ground(a,p);}if(s->timer>(int)i->frames[3]+8){s->attacks++;s->phase=3;anim(s,1);}}
 }
 if(s->phase==5){s->timer++;
  if(!s->mode){fastturn(a,yaw(s->ex,s->ez));float speed=flt(14);if(s->timer<8)speed*=flt(s->timer)/flt(8);if(s->timer>40)speed*=flt(49-s->timer)/flt(9);
   float x=AT(float,a,0x24),y=AT(float,a,0x28),z=AT(float,a,0x2c);AT(float,a,0x24)+=s->ex*speed;AT(float,a,0x2c)+=s->ez*speed;ground(a,p);float mx=AT(float,a,0x24)-x,mz=AT(float,a,0x2c)-z;
   if(absf(AT(float,a,0x28)-y)>flt(50)||AT(float,a,0x88)<flt(-3000)||AT(float,a,0x8c)>flt(80)){AT(float,a,0x24)=x;AT(float,a,0x28)=y;AT(float,a,0x2c)=z;s->blocked=3;}else if(mx*mx+mz*mz<flt(4))s->blocked++;else s->blocked=0;
   if(s->timer>=48||s->blocked>=3){s->mode=1;s->timer=0;anim(s,0);}
  }else{fastturn(a,yaw(dx,dz));ground(a,p);if(s->timer>=12&&(dist<flt(550*550)||s->pressured)){s->phase=3;s->cooldown=100;s->attacks=s->damage=0;s->burst=20;anim(s,1);sound(a,0x388d);}}
 }
 if(s->burst&&s->phase==3)s->burst--;
 if(s->phase==4&&(!s->mode||s->timer>=9))ground(a,p);if((s->phase==3||s->phase==5)&&s->tick%9==0)sound(a,0x388c);
 AT(s16,a,COLL+0x42)=s->anim==2?260:160;FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLL);if(!s->hurt)FN(int(*)(void*,void*,void*),0x800e2500)(p,p+0x18884,a+COLL);
 AT(s16,a,BITE+0x46)=integer(AT(float,a,0x24)+s->vx*flt(95));AT(s16,a,BITE+0x48)=integer(AT(float,a,0x28)+flt(10));AT(s16,a,BITE+0x4a)=integer(AT(float,a,0x2c)+s->vz*flt(95));
 if(s->phase==4&&s->mode==1&&s->timer>=2&&s->timer<10)FN(int(*)(void*,void*,void*),0x800e2318)(p,p+0x18884,a+BITE);else{AT(u8,a,BITE+0x10)&=~6;AT(u8,a,BITE+0x2d)&=~2;}
 FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+COLL);
}
void draw(u8*a,u8*p,Data*i){State*s=S(a);if(!s->phase||s->phase==7||s->phase==8||s->phase==10||(s->phase==6&&s->animTick>=LAST))return;
 if(s->phase==9){if(!s->mesh)return;u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);emit(head,0xdb060018,(u32)s->mesh&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x06001290);FN(void(*)(void*,u32),0x800bdd44)(p,0x06001470);emit(head,0xdb060018,AT(u32,(u8*)0x801efa00,24));return;}
 u8*mesh=s->mesh;int n=i->frames[s->anim],f=s->animTick*(s->anim==1?(s->phase==2?4:s->phase==5?3:2):1);if(s->anim==0||s->anim==1)f%=n;else if(f>=n)f=n-1;
#ifdef SPIDER_BROOD
 if(s->phase==BROOD)f=(s->timer<18||s->timer>160?(s->timer>>1):(s->timer>>3))&3;
 else
#endif
 if(s->loaded!=s->anim){FN(void(*)(void*,u32,u32),0x80080ce0)(s->poses,i->start[s->anim],n*i->bones*24);s->loaded=s->anim;}s->buffer^=1;u8*dst=a+MAT+s->buffer*i->bones*64;u8*indices=s->poses+f*i->bones*24;
 for(int j=0;j<i->bones;j++){s16*src=(s16*)(indices+j*24);for(int col=0;col<4;col++)for(int row=0;row<4;row++){int k=col*4+row,v=row==3?(col==3?65536:0):(int)src[col*3+row]*(col<3?4:16384);if(col==3&&(row==0||row==2))v=((int)src[col*3+row]-(int)((s16*)indices)[col*3+row])*16384;AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;}}
 u8*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);FN(void(*)(void*),0x8012c73c)(gfx);emit(head,0xdb06003c,(u32)s->vertices2&0x1fffffff);emit(head,0xdb060034,(u32)s->vertices&0x1fffffff);emit(head,0xdb060038,(u32)s->textures&0x1fffffff);emit(head,0xdb06002c,(u32)mesh&0x1fffffff);emit(head,0xdb060030,(u32)dst&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);
#ifdef SPIDER_BROOD
 if(s->phase==BROOD&&s->living){
  FN(void(*)(void*,Gfx**,void*),s->poses+BROOD_BANK+i->drawEntry)(a,head,i);
  FN(void(*)(void*),0x8012c73c)(gfx);
 }
#endif
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));emit(head,0xdb060034,AT(u32,(u8*)0x801efa00,52));emit(head,0xdb060038,AT(u32,(u8*)0x801efa00,56));emit(head,0xdb06003c,AT(u32,(u8*)0x801efa00,60));
}

#endif // BROOD_CODE_ONLY
