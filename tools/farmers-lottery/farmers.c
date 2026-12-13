#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct{u32 self,update,draw,mesh,display,poses,bones,frames,visitor,visitorDL,visitorPoses;float pitch,volume;s8 reverb;}Info;
typedef struct{u32 a,b;}Gfx;
INLINE u8*base(Info*i){return (u8*)i-i->self;}
INLINE int alien(u8*a){return(AT(u32,a,0x4ac)&0x20)!=0;}
INLINE int wario(u8*a){int t=AT(u16,a,0x1c)&0x1ff;return t==2||t==4;}
INLINE void emit(Gfx**h,u32 a,u32 b){(*h)->a=a;(*h)->b=b;++*h;}
INLINE int vocal(int id){return(id>=0x6854&&id<=0x6857)||(id>=0x687c&&id<=0x687e);}
INLINE void lowVoice(u8*pos,int id,Info*i){FN(void(*)(int,void*,int,void*,void*,void*),0x801a6bbc)(id,pos,4,&i->pitch,&i->volume,&i->reverb);}
void voice(u8*a,int id,int unused,Info*i){if(vocal(id)){if(alien(a))lowVoice(a+0xec,id,i);return;}FN(void(*)(void*,int),0x800b8c4c)(a,id);}
void randomVoice(u8*pos,int id,int count,Info*i){if(vocal(id)){if(alien(pos-0xec))lowVoice(pos,id,i);return;}FN(void(*)(void*,int,int),0x801a073c)(pos,id,count);}
void update(u8*a,u8*p,Info*i){FN(void(*)(void*,void*),base(i)+i->update)(a,p);if((AT(u16,a,0x1c)&0x1ff)==4&&!alien(a)&&AT(float,a,0x98)<flt(220)){if(!AT(u16,a,0x4f2)){AT(s16,a,0x4f0)=AT(s16,a,0xbe);AT(u16,a,0x4f2)=1;}s16 turn=AT(s16,a,0x92)-AT(s16,a,0x4f0);if(turn>1024)turn=1024;if(turn<-1024)turn=-1024;AT(s16,a,0x4f0)+=turn;AT(s16,a,0xbe)=AT(s16,a,0x4f0);}else AT(u16,a,0x4f2)=0;if(wario(a)||alien(a)){AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(alien(a)?95:(AT(u16,a,0x1c)&0x1ff)==2?105:62);AT(float,a,0x44)=AT(float,a,0x2c);}}
void draw(u8*a,u8*p,Info*i){
 if(!alien(a)&&!wario(a)){FN(void(*)(void*,void*),base(i)+i->draw)(a,p);return;}
 u8*b=base(i),*gfx=AT(u8*,p,0);Gfx**head=(Gfx**)(gfx+0x2b0);u32 tick=AT(u32,p,0x18840);FN(void(*)(void*),0x8012c73c)(gfx);
 if(alien(a)){
  u8*v=b+i->visitor;emit(head,0xdb06003c,(u32)v&0x1fffffff);emit(head,0xdb060034,(u32)(v+i->visitorPoses+((tick/3)%20)*1024)&0x1fffffff);
  FN(void(*)(int,int),0x80181a3c)(-32768,1);FN(void(*)(float,float,float,int),0x8018132c)(flt(0),flt(80)/AT(float,a,0x5c),flt(0),1);float scale=flt(3)/flt(4);FN(void(*)(float,float,float,int),0x8018142c)(scale,scale,scale,1);FN(void(*)(void*,u32),0x800bdd44)(p,i->visitorDL);
  emit(head,0xdb06003c,AT(u32,(u8*)0x801efa00,60));emit(head,0xdb060034,AT(u32,(u8*)0x801efa00,52));
 }else{
  if((AT(u16,a,0x1c)&0x1ff)==2)FN(void(*)(float,float,float,int),0x8018132c)(flt(0),flt(40)/AT(float,a,0x5c),flt(0),1);
  u8*mesh=b+i->mesh,*dst=a+0x500+(tick&1)*i->bones*64;s16*src=(s16*)(mesh+i->poses+((tick/2)%i->frames)*i->bones*24);
  for(int j=0;j<i->bones;j++)for(int col=0;col<4;col++)for(int row=0;row<4;row++){int k=col*4+row,v=row==3?(col==3?65536:0):(int)src[j*12+col*3+row]*(col<3?4:4096);AT(u16,dst,j*64+k*2)=(u32)v>>16;AT(u16,dst,j*64+32+k*2)=v;}
  emit(head,0xdb06002c,(u32)mesh&0x1fffffff);emit(head,0xdb060030,(u32)dst&0x1fffffff);float factor=(flt(1)/flt(16))/AT(float,a,0x58);FN(void(*)(float,float,float,int),0x8018142c)(factor,factor,factor,1);FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->display);emit(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));emit(head,0xdb060030,AT(u32,(u8*)0x801efa00,48));
 }
}
