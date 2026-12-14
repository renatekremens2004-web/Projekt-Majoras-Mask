#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct{int init,update;u32 clips[4],frames[4],scripts[5];u16 texts[5];u16 pad;}Data;
typedef struct{u32 mark,tick,phase,script,encounter,oldFlags,blend;s16 origin[60],last[60];float eye[3],at[3];}State;
_Static_assert(sizeof(State)<=0x140,"extended Wizrobe state");
#define STATE(a) ((State*)((a)+0xd80))
INLINE int encounter(u8*a,u8*p){int sc=AT(u16,p,0xa4);if(sc==0x21)return AT(s8,a,3)==12?1:0;if(sc==0x1d)return 2;if(sc==0x18)return 3;if(sc==0x60)return 4;return -1;}
INLINE void frame(u8*a,u8*p,State*s,int amount){
 int id=AT(s16,a,0x74e);if(id<0||id>=4)return;u8*c=AT(u8*,p,0x800+id*4);if(!c)return;
 float dx=s->eye[0]-AT(float,a,0x24),dz=s->eye[2]-AT(float,a,0x2c),length=rootf(dx*dx+dz*dz);if(length<flt(1))length=flt(1);
 float blend=flt(amount)/flt(8);
 for(int j=0;j<3;j++){
  float point=AT(float,a,0x24+j*4),targetAt=point+(j==1?flt(25):flt(0));
  float targetEye=point+(j==1?flt(90):(j==0?dx:dz)*flt(300)/length);
  AT(float,c,0x50+j*4)=s->at[j]+(targetAt-s->at[j])*blend;
  AT(float,c,0x5c+j*4)=AT(float,c,0x74+j*4)=s->eye[j]+(targetEye-s->eye[j])*blend;
 }
}
INLINE int delta(int a,int b){return(s16)(b-a);}
INLINE void original(u8*a,u8*p,Data*i){((void(*)(void*,void*))((u8*)i+i->update))(a,p);}
void init(u8*a,u8*p,Data*i){((void(*)(void*,void*))((u8*)i+i->init))(a,p);State*s=STATE(a);s->mark=0x575a5242;s->tick=s->phase=s->script=s->blend=0;s->encounter=encounter(a,p);}
void update(u8*a,u8*p,Data*i){
 State*s=STATE(a);if(s->mark!=0x575a5242||s->encounter>4){original(a,p,i);return;}
 if(s->phase==0&&AT(u8,a,0x3cb)==4){
  s->phase=1;s->tick=s->script=0;s->oldFlags=AT(u32,a,4);AT(u32,a,4)|=0x100000;
  for(int j=0;j<60;j++)s->origin[j]=AT(s16,a,0x188+j*2);
  AT(u16,a,0x116)=i->texts[s->encounter];
  int id=AT(s16,a,0x74e);u8*c=AT(u8*,p,0x800+id*4);
  for(int j=0;j<3;j++){s->eye[j]=AT(float,c,0x5c+j*4);s->at[j]=AT(float,c,0x50+j*4);}
 }
 if(s->phase==1||s->phase==2){
  AT(s16,a,0x3b4)=10;original(a,p,i);
  if(s->phase==1){
   int clip=s->encounter==0?1:s->encounter==1?0:s->encounter==2?2:s->encounter==3?3:(s->tick/70)%3;
   int time=s->tick*(clip==3?512:640),n=i->frames[clip],f=(time>>8)%n,g=(f+1)%n,frac=time&255;
   s16*v=(s16*)((u8*)i+i->clips[clip]);int blend=s->tick<8?s->tick:8;
   for(int j=0;j<60;j++){
    int a0=v[f*60+j],a1=v[g*60+j],wanted=a0+((j<3?a1-a0:delta(a0,a1))*frac)/256;
    int val=s->origin[j]+((j<3?wanted-s->origin[j]:delta(s->origin[j],wanted))*blend)/8;
    AT(s16,a,0x188+j*2)=s->last[j]=val;
   }
   /* Keep the native jaw, staff and face attached while he shouts. */
   AT(s16,a,0x188+12*6+4)+=(s->tick%12<6?1:-1)*900;
   frame(a,p,s,blend);
   if(s->tick==0||s->tick%90==0)FN(void(*)(void*,int),0x800b8c4c)(a,s->tick==0?0x38a7:0x38b0);
   s->tick++;
   if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+i->scripts[s->encounter],0,&s->script)){s->phase=2;s->blend=0;}
  }else{
   int blend=++s->blend;if(blend>8)blend=8;
   for(int j=0;j<60;j++){int wanted=AT(s16,a,0x188+j*2);AT(s16,a,0x188+j*2)=s->last[j]+((j<3?wanted-s->last[j]:delta(s->last[j],wanted))*blend)/8;}
   frame(a,p,s,8-blend);
   if(blend==8){s->phase=3;AT(u32,a,4)=s->oldFlags;AT(s16,a,0x3b4)=1;}
  }
  return;
 }
 original(a,p,i);
}
