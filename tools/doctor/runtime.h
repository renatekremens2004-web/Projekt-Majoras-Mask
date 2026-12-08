typedef unsigned int u32;typedef unsigned short u16;typedef signed short s16;typedef unsigned char u8;typedef signed char s8;
#define AT(t,a,o) (*(volatile t*)((u8*)(a)+(o)))
#define FN(t,a) ((t)(a))
#define INLINE static inline __attribute__((always_inline))
#define SAVE ((u8*)0x801e6ef0)
INLINE float flt(int x){float y;__asm__("mtc1 %1, %0\n\tcvt.s.w %0, %0":"=f"(y):"r"(x));return y;}
INLINE int integer(float x){int y;__asm__("trunc.w.s $f0,%1\n\tmfc1 %0,$f0":"=r"(y):"f"(x):"$f0");return y;}
INLINE float absf(float x){return x<flt(0)?-x:x;}
INLINE float rootf(float x){float y;__asm__("sqrt.s %0,%1":"=f"(y):"f"(x));return y;}
typedef struct{u8 day,scene;s8 room;u8 flags;u32 start,end;u16 dialogue,n;u32 path,unused[3];}Phase;
typedef struct{u32 time;u16 yaw,pad;float x,y,z;}Way;
typedef struct{u32 count;int phasesDelta;int drawDelta;int meshDelta;u32 model,rig;u32 scripts[17];u16 first[17];u16 pad;u8 collider[44];}Info;
_Static_assert(sizeof(Phase)==32,"phase");
_Static_assert(sizeof(Info)==172,"info");
INLINE u32 clocktime(void){u32 t=AT(u16,SAVE,0xc);return t<0x4000?t+0x10000:t;}
INLINE Phase* findPhase(u8*p,Info*i){
 if(AT(u8,SAVE,0x3f42)!=2)return 0;
 Phase*r=(Phase*)((u8*)i+i->phasesDelta);int d=AT(int,SAVE,0x18),sc=AT(u16,p,0xa4);u32 t=clocktime();
 for(int j=0;j<i->count;j++)if(r[j].day==d&&r[j].scene==sc&&t>=r[j].start&&t<r[j].end)return r+j;
 return 0;
}
INLINE void position(Info*i,Phase*r,float*out,u16*yaw){
 Way*w=(Way*)((u8*)i+i->phasesDelta+r->path+4);u32 t=clocktime();int j=0;
 while(j<r->n-2&&t>=w[j+1].time)j++;
 float a=r->n<2||t<=w[0].time?flt(0):t>=w[r->n-1].time?flt(1):flt(t-w[j].time)/flt(w[j+1].time-w[j].time);
 if(r->n<2){out[0]=w[0].x;out[1]=w[0].y;out[2]=w[0].z;*yaw=w[0].yaw;return;}
 out[0]=w[j].x+(w[j+1].x-w[j].x)*a;out[1]=w[j].y+(w[j+1].y-w[j].y)*a;out[2]=w[j].z+(w[j+1].z-w[j].z)*a;*yaw=w[j].yaw;
}
INLINE int expectedRoom(u8*p,float*z){return AT(u16,p,0xa4)==0x29?z[2]>flt(440)?0:1:0;}
INLINE int roomLoaded(u8*p,int room){return AT(s8,p,0x186e0)==room||AT(s8,p,0x186f4)==room;}
INLINE int variant(u16 letter){
 if(letter=='A')return AT(u16,SAVE,0x2a)>0?3:AT(u8,SAVE,0x20)==4?0:AT(u8,SAVE,0x20)==3?1:2;
 if(letter=='B')return 4;if(letter=='C')return 5;if(letter=='D')return 6;
 if(letter=='E')return AT(u8,SAVE,0x21)?8:7;
 if(letter=='F'){int masks=0;for(int j=24;j<48;j++)if(AT(u8,SAVE,0x70+j)!=255)masks++;
  return AT(u8,SAVE,0x20)==4&&(AT(u16,SAVE,0x6c)&15)&&AT(u8,SAVE,0x70)==0&&masks>=4?9:10;}
 if(letter=='G')return 11;if(letter=='H')return AT(u8,SAVE,0xf06)&4?13:12;
 if(letter=='I')return 14;if(letter=='J')return AT(u8,SAVE,0xf00)&64?15:14;return 16;
}
