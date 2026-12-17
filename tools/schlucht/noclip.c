/* A small room actor for Termina Field. The encounter itself is loaded only
 * after the transition. Scene 0x0F is unused, including its saved flags. */
#include "../doctor/runtime.h"
#define SCHEDULE AT(u32,SAVE,0x4094)
#define RESET_COUNT AT(u16,SAVE,0x2a)
#define SIGNATURE 0xd6000000u
#define REPEAT (1u << 22)
#define VALUE_MASK 0x7ffu
#define PLAYER ((u8*)AT(u8*,p,0x1ccc))
#define TRANSITION AT(u8,p,0x18875)
#define MODEL_Y(link) AT(float,link,0xc4)

typedef struct {
    int walking, falling, delay, committed;
    float originalOffset;
} Fall;
#define FALL(a) ((Fall*)((a)+0x144))

INLINE u32 random_seed(u8 *p) {
    u32 count;
    __asm__("mfc0 %0,$9" : "=r"(count));
    u32 seed=count^AT(u32,p,0x18840)^(AT(u16,SAVE,0xc)*1013904223u);
    seed^=seed>>16;
    seed*=0x7feb352du;
    return seed^(seed>>15);
}

void init(u8 *a,u8 *p) {
    Fall *s=FALL(a);
    s->walking=s->falling=s->committed=0;
    s->delay=38+random_seed(p)%95;
}

void destroy(u8 *a,u8 *p) {
    Fall *s=FALL(a);
    u8 *link=PLAYER;
    if(link && s->falling && !s->committed)MODEL_Y(link)=s->originalOffset;
}

void update(u8 *a,u8 *p) {
    Fall *s=FALL(a);
    u8 *link=PLAYER;
    if(!link || AT(u8,SAVE,5))return;
    if(s->committed){
        MODEL_Y(link)=s->originalOffset-flt(12*12*37);
        return;
    }
    if(s->falling){
        if(TRANSITION){
            MODEL_Y(link)=s->originalOffset;
            s->falling=0;
            return;
        }
        int frame=++s->falling;
        // Move only the player model through the floor for the short fall.
        // Leave the native floor and collision state intact for the rest of the map.
        MODEL_Y(link)=s->originalOffset-flt(frame*frame*37);
        if(frame<12)return;

        u32 state=SCHEDULE;
        u32 cycle=RESET_COUNT;
        u32 old=(state>>11)&VALUE_MASK;
        u32 gap=(state&REPEAT)?old:2*(cycle-old);
        if(gap<2)gap=2;
        u32 next=cycle+gap;
        if(next>VALUE_MASK)next=VALUE_MASK;
        SCHEDULE=SIGNATURE|REPEAT|(gap<<11)|next;
        AT(u16,p,0x1887a)=0x1a00;
        AT(u8,p,0x1887f)=2;
        TRANSITION=20;
        s->committed=1;
        return;
    }

    u32 cycle=RESET_COUNT;
    u32 state=SCHEDULE;
    if((state&0xff000000u)!=SIGNATURE){
        u32 first=cycle+1+random_seed(p)%3;
        state=SIGNATURE|(cycle<<11)|(first<999?first:999);
        SCHEDULE=state;
    }
    u32 earliest=state&VALUE_MASK;
    if(cycle<earliest || !s->delay)return;
    // On the earliest cycle, each safe outing has a chance; on later cycles
    // the first safe outing wins. A capped native reset count remains usable.
    if(TRANSITION || AT(u8,p,0x1f2c) || AT(u8,link,0x394) ||
       AT(u8,p,0x1682e) || AT(u8*,link,0x730) ||
       (AT(u32,link,0xa6c)&0x284028c0u) ||
       (AT(u16,link,0x90)&0x21)!=1 || AT(float,link,0x70)<flt(2)){
        s->walking=0;
        return;
    }
    if(++s->walking<s->delay)return;
    if(cycle==earliest && cycle!=999 && random_seed(p)%3!=0){
        s->walking=0;
        s->delay=0;
        return;
    }
    if(!FN(int(*)(void*,void*,int),0x800b6fd0)(p,a,7))return;
    s->originalOffset=MODEL_Y(link);
    s->falling=1;
}
