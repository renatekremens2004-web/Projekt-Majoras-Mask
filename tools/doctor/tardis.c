#include "runtime.h"
typedef struct{u32 cmd,arg;}Gfx;
void init(u8*a,u8*p,Info*i){AT(float,a,0x58)=AT(float,a,0x5c)=AT(float,a,0x60)=(flt(1)/flt(16));}
void destroy(u8*a,u8*p,Info*i){}
void update(u8*a,u8*p,Info*i){}
void draw(u8*a,u8*p,Info*i){u8*mesh=(u8*)i+i->meshDelta;
 FN(void(*)(void*),0x8012c73c)(AT(u8*,p,0));
 Gfx**head=(Gfx**)(AT(u8*,p,0)+0x2b0);
 (*head)->cmd=0xdb06002c;(*head)->arg=(u32)mesh&0x1fffffff;(*head)++;
 FN(void(*)(void*,u32),0x800bdd44)(p,0x0b000000|i->model);
 (*head)->cmd=0xdb06002c;(*head)->arg=AT(u32,(u8*)0x801efa00,44);(*head)++;
}
