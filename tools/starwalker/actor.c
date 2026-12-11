/* Native PAL Rev.1 guest. No save flags, rewards or dungeon state writes. */
#include "../doctor/runtime.h"
typedef struct {u32 display,rig;u16 text,room;u32 script;} Placement;
typedef struct {u32 count;u8 collider[44];Placement places[];} Guest;
typedef struct {u32 a,b;} Gfx;
INLINE void emit(Gfx**p,u32 a,u32 b){(*p)->a=a;(*p)->b=b;++*p;}
#define TALK 0x148
#define TICK 0x14c
#define COLL 0x150
INLINE Placement* config(u8*a,Guest*i){int n=AT(u16,a,0x1c);return n<i->count?i->places+n:0;}
void init(u8*a,u8*p,Guest*i){
 Placement*c=config(a,i);if(!c){FN(void(*)(void*),0x800b670c)(a);return;}
 AT(int,a,TALK)=AT(int,a,TICK)=AT(int,a,0x1a0)=0;
 AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=flt(1)/flt(100);
 AT(s16,a,0xbc)=0;AT(s16,a,0xc0)=AT(u16,a,0x1c)==4?(s16)0x8000:0;
 FN(void(*)(void*,float,void*,float),0x800b3b14)(a+0xbc,flt(0),(void*)0x800b3f30,flt(12));
 FN(int(*)(void*,void*,void*,void*),0x800e1134)(p,a+COLL,a,i->collider);
 if(AT(u16,a,0x1c)==4)AT(s16,a,COLL+0x44)=-40;
}
void destroy(u8*a,u8*p,Guest*i){FN(void(*)(void*,void*),0x800e0fac)(p,a+COLL);}
void update(u8*a,u8*p,Guest*i){
 Placement*c=config(a,i);if(!c)return;AT(int,a,TICK)++;
 int inverted=AT(u16,a,0x1c)==4;
 if(AT(float,a,0x98)<flt(180)||AT(int,a,TALK)){int turn=(s16)(AT(s16,a,0x92)-AT(s16,a,0xbe));if(turn>768)turn=768;if(turn< -768)turn=-768;AT(s16,a,0x32)=AT(s16,a,0xbe)+=turn;}
 if(AT(int,a,TALK)){
  if(FN(int(*)(void*,void*,void*,void*,void*),0x8010bd58)(a,p,(u8*)i+c->script,0,a+0x1a0))AT(int,a,TALK)=AT(int,a,0x1a0)=0;
 }else if(FN(int(*)(void*,void*),0x800b8254)(a,p)){
  AT(int,a,TALK)=1;AT(int,a,0x1a0)=0;
 }else{AT(u16,a,0x116)=c->text;FN(int(*)(void*,void*,float,int),0x800b8364)(a,p,flt(inverted?150:110),0);}
 AT(float,a,0x3c)=AT(float,a,0x24);AT(float,a,0x40)=AT(float,a,0x28)+flt(inverted?-22:32);AT(float,a,0x44)=AT(float,a,0x2c);
 // Keep the native conversation camera below the ceiling and frame the guest.
 // Only KeepOn3's private target for this conversation is changed, not global settings.
 if(inverted&&AT(int,a,TALK)){
  u8*cam=(u8*)AT(u8*,p,0x800+4*AT(s16,p,0x810));
  if(cam&&AT(s16,cam,0x144)==11&&AT(u8*,cam,0xa8)==a&&AT(u8*,cam,0x3c)==a){AT(float,cam,0x44)=AT(float,a,0x28)-flt(25);AT(float,cam,0x20)=flt(45);}
 }
 float heldY=AT(float,a,0x28);FN(void(*)(void*,void*,float,float,float,int),0x800b763c)(p,a,flt(0),flt(0),flt(0),4);if(inverted)AT(float,a,0x28)=heldY;
 FN(void(*)(void*,void*),0x800e7bb8)(a,a+COLL);
 FN(int(*)(void*,void*,void*),0x800e26e8)(p,p+0x18884,a+COLL);
}
void draw(u8*a,u8*p,Guest*i){
 Placement*c=config(a,i);if(!c)return;
 u8*room=(u8*)(AT(s8,p,0x186e0)==AT(s8,a,3)?AT(u8*,p,0x186ec):AT(s8,p,0x186f4)==AT(s8,a,3)?AT(u8*,p,0x18700):0);if(!room)return;
 int phase=(AT(int,a,TICK)/3)&31;u8*gfx=(u8*)AT(u8*,p,0);FN(void(*)(void*),0x8012c73c)(gfx);Gfx**head=(Gfx**)(gfx+0x2b0);
 emit(head,0xdb06000c,(u32)room&0x1fffffff);
 emit(head,0xdb060034,((u32)room+c->rig+phase*7*64)&0x1fffffff);
 FN(void(*)(void*,u32),0x800bdd44)(p,c->display);
 emit(head,0xdb06000c,AT(u32,(u8*)0x801efa00,12));emit(head,0xdb060034,AT(u32,(u8*)0x801efa00,52));
}
