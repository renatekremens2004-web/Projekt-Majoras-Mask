typedef unsigned int u32;typedef unsigned short u16;typedef signed short s16;typedef unsigned char u8;typedef struct{u32 cmd,arg;}Gfx;
#define AT(t,a,o) (*(volatile t*)((u8*)(a)+(o)))
#define FN(t,a) ((t)(a))
#define INLINE static inline __attribute__((always_inline))
INLINE float flt(int x){float y;__asm__("mtc1 %1, %0\n\tcvt.s.w %0, %0":"=f"(y):"r"(x));return y;}
typedef struct{u32 model[2],mask,empty,meshDelta;int cbDelta;u32 script[8];u16 first[4];u16 maskAt[2];u32 drawDelta;}Info;
#define Stage(a) AT(int,a,0x144)
#define Pos(a) AT(int,a,0x148)
#define Timer(a) AT(int,a,0x14c)
#define Lock(a) AT(u8*,a,0x150)
#define Mask(a) AT(int,a,0x154)
#define Role(a) (AT(u16,a,0x1c)&1)
#define Loc(a) (AT(u16,a,0x1c)>>1)
#define SAVE ((u8*)0x801e6ef0)
INLINE void emit(Gfx**h,u32 cmd,u32 arg){(*h)->cmd=cmd;(*h)->arg=arg;(*h)++;}
INLINE u8* partner(u8*a,u8*p){u8*q=AT(u8*,p,0x1ce4);for(;q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x2b&&AT(u16,q,0x1c)==(AT(u16,a,0x1c)^1))return q;return (void*)0;}
INLINE void focus(u8*a,int lying){AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(lying?12:(Role(a)?55:60));AT(float,a,0x44)=AT(float,a,0x2c)-flt(lying?51:0);}
INLINE int valid(int loc){int day=AT(int,SAVE,0x18),time=AT(u16,SAVE,0xc),exploded=AT(u8,SAVE,0xf5b)&0x20;if(day!=1||AT(u8,SAVE,0x3f42)!=2)return 0;switch(loc){case 0:return !exploded&&time>=0x4000&&time<0x8000;case 1:return exploded;case 2:return !exploded&&time>=0x8000&&time<0xc000;case 3:return !exploded&&(time<0x4000||time>=0xc000);}return 0;}
void init(u8*a,u8*p,Info*i){AT(u32,a,0x58)=AT(u32,a,0x5c)=AT(u32,a,0x60)=Role(a)?0x3d691841:0x3d800000;Stage(a)=Pos(a)=Timer(a)=Mask(a)=0;Lock(a)=0;AT(u8,a,0x1f)=6;}
void destroy(u8*a,u8*p,Info*i){u8*b=partner(a,p);if(b&&Lock(b)==a){Lock(b)=0;Stage(b)=0;}}
int launch_cb(u8*a,u8*p){if(Stage(a)==1){Stage(a)=2;Timer(a)=0;}return Timer(a)>=65;}
void update(u8*a,u8*p,Info*i){
 int loc=Loc(a),role=Role(a);u8*b=partner(a,p);u8*leader=Lock(a);int busy=Stage(a)==1||Stage(a)==2||(leader&&(Stage(leader)==1||Stage(leader)==2));
 if(!valid(loc)&&!busy){AT(u32,a,0x13c)=0;AT(u32,a,4)&=~1u;return;}
 AT(u32,a,0x13c)=(u32)((u8*)i+i->drawDelta);AT(u32,a,4)|=1;AT(s16,a,0xbc)=loc==1?-16384:0;
 if(loc==1)AT(float,a,0x28)=AT(float,a,0xc)+flt(4);
 if(loc!=1&&busy&&Stage(a)!=2&&!(leader&&Stage(leader)==2)){int dy=(s16)(AT(s16,a,0x92)-AT(s16,a,0xbe));if(dy>1536)dy=1536;if(dy< -1536)dy= -1536;AT(s16,a,0xbe)+=dy;}
 focus(a,loc==1);if(!b)return;AT(u8*,a,0x124)=b;
 if(leader){if(Stage(leader)==2){int t=Timer(leader);AT(float,a,0x28)=AT(float,a,0xc)+flt(t*16-t*t/10);AT(s16,a,0xc0)=(s16)(t*(role?160:-160));Mask(a)=0;focus(a,0);}return;}
 if(Stage(a)==2){
  int t=++Timer(a);Mask(a)=Mask(b)=0;
  if(t==1){AT(u8,SAVE,0xf5b)|=0x20;u8*wearer=role?a:b;u8*bomb=FN(u8*(*)(void*,void*,int,float,float,float,int,int,int,int),0x800ba9e4)(p+0x1ca0,p,9,AT(float,wearer,0x24),AT(float,wearer,0x28)+flt(54),AT(float,wearer,0x2c),0,0,0,0);if(bomb){AT(s16,bomb,0x1f0)=0;AT(u8,bomb,0x1a0)=0;}}
  AT(float,a,0x28)=AT(float,a,0xc)+flt(t*16-t*t/10);AT(s16,a,0xc0)=(s16)(t*(role?160:-160));
  AT(float,b,0x28)=AT(float,b,0xc)+flt(t*16-t*t/10);AT(s16,b,0xc0)=(s16)(t*(role?-160:160));focus(a,0);focus(b,0);
 }
 if(Stage(a)==1||Stage(a)==2){
  u8*script=(u8*)i+i->script[loc*2+role];void*cb=loc==0?(u8*)i+i->cbDelta:(void*)0;
  int done=FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,script,cb,a+0x148);
  if(loc==0&&Stage(a)==1&&Pos(a)>=i->maskAt[role]){Mask(a)=role;Mask(b)=!role;}
  if(done){Pos(a)=0;Lock(b)=0;Mask(a)=Mask(b)=0;
   if(loc==0){Stage(a)=Stage(b)=3;AT(u32,a,0x13c)=AT(u32,b,0x13c)=0;AT(u32,a,4)&=~1u;AT(u32,b,4)&=~1u;}
   else Stage(a)=0;
  }return;
 }
 if(Stage(a)==3)return;
 if(FN(int(*)(void*,void*),0x800b8254)(a,p)){Stage(a)=1;Pos(a)=0;Lock(b)=a;AT(u8*,b,0x124)=a;return;}
 AT(u16,a,0x116)=i->first[loc];if(!FN(int(*)(void*),0x80123894)(p))FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(90),0);
}
void draw(u8*a,u8*p,Info*i){u8*g=AT(u8*,p,0);Gfx**head=(Gfx**)(g+0x2b0);u8*mesh=(u8*)i+i->meshDelta;
 emit(head,0xdb06002c,(u32)mesh&0x1fffffff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->model[Role(a)]);
 if(Mask(a)&&Role(a)){
  emit(head,0xdb060028,(u32)(mesh+i->mask)&0x1fffffff);emit(head,0xdb060024,(u32)(mesh+i->empty)&0x1fffffff);
  emit(head,0xfb000000,0x000000ff);FN(void(*)(void*,u32),0x800bdd44)(p,0x0a0005c0);
  emit(head,0xdb060028,AT(u32,(u8*)0x801efa00,40));emit(head,0xdb060024,AT(u32,(u8*)0x801efa00,36));
 }
 emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
}
