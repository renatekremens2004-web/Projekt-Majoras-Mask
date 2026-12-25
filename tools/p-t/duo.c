typedef unsigned int u32;typedef unsigned short u16;typedef signed short s16;typedef unsigned char u8;typedef struct{u32 cmd,arg;}Gfx;
#define AT(t,a,o) (*(t volatile *)((u8*)(a)+(o)))
#define FN(t,a) ((t)(a))
#define INLINE static inline __attribute__((always_inline))
INLINE float flt(int x){float y;__asm__("mtc1 %1, %0\n\tcvt.s.w %0, %0":"=f"(y):"r"(x));return y;}
#define Stage(a) AT(int,a,0x144)
#define Pos(a) AT(int,a,0x148)
#define Role(a) (AT(u16,a,0x1c)&1)
#define SAVE ((u8*)0x801e6ef0)
INLINE void emit(Gfx**h,u32 cmd,u32 arg){(*h)->cmd=cmd;(*h)->arg=arg;(*h)++;}
INLINE u8* partner(u8*a,u8*p){u8*q=AT(u8*,p,0x1ce4);for(;q;q=AT(u8*,q,0x12c))if(AT(u16,q,0)==0x5a&&AT(u16,q,0x1c)==(AT(u16,a,0x1c)^1))return q;return (void*)0;}
typedef struct {u32 offset[2],dl[2],script[12];u16 first[4];} Info;
#define Heard(a) AT(u32,a,0x14c)
#define Bit(a) AT(u32,a,0x150)
#define Script(a) AT(u32,a,0x154)
void init(u8*a,u8*p,Info*i){
 AT(u32,a,0x58)=AT(u32,a,0x5c)=AT(u32,a,0x60)=0x3d800000;
 Stage(a)=Pos(a)=Heard(a)=0;
 for(int k=0;k<12;k+=4)AT(u32,a,0x3c+k)=AT(u32,a,0x24+k);
 AT(float,a,0x40)+=flt(Role(a)?65:33);
}
void destroy(u8*a,u8*p,Info*i){}
void update(u8*a,u8*p,Info*i){
 u8*b=partner(a,p);if(!b||Stage(b)||AT(u8,SAVE,0x3f42)!=2)return;
 AT(u8*,a,0x124)=b;
 if(Stage(a)){
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+Script(a),0,a+0x148)){
   Heard(a)|=Bit(a);Heard(b)=Heard(a);Stage(a)=Pos(a)=0;
  }
  return;
 }
 int d=AT(int,SAVE,0x18)-1;if((unsigned)d>=3)return;
 unsigned bit=1u<<(d+(AT(u8,SAVE,0x20)==2?3:0));
 int repeat=(Heard(a)&bit)!=0;
 if(FN(int(*)(void*,void*),0x800b8254)(a,p)){
  Stage(a)=1;Pos(a)=0;Bit(a)=bit;
  Script(a)=i->script[4*d+2*repeat+Role(a)];return;
 }
 AT(u16,a,0x116)=i->first[repeat?3:d];
 if(!FN(int(*)(void*),0x80123894)(p))FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(90),0);
}
void draw(u8*a,u8*p,Info*i){
 Gfx**h=(Gfx**)(AT(u8*,p,0)+0x2b0);
 int r=Role(a);
 emit(h,0xdb06002c,AT(u32,(u8*)0x801efa00,12)+i->offset[r]);
 FN(void(*)(void*,u32),0x800bdd44)(p,i->dl[r]);
 emit(h,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
}
