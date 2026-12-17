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
#define FALL_FRAMES 38
#define HOLD_FRAMES 12

typedef struct {
    int walking, falling, delay, committed;
    float originalOffset, depth, cameraX, cameraZ, scale;
    s16 setting, mode, roll;
    u16 muted;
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

INLINE u8 *active_camera(u8 *p) {
    return (u8*)AT(u8*,p,0x800+4*AT(u16,p,0x810));
}

INLINE void freeze_audio(Fall *s,int mute) {
    // Mute the sequence players as well as the sound-effects and ambience
    // players. A hard cut here reads as a stalled console.
    for(u32 player=0;player<5;player++)
        FN(void(*)(u32),0x801a9868)(0x40010000|(player<<24)|(mute?0:127));
    s->muted=mute;
}

INLINE void fall_camera(Fall *s,u8 *p,u8 *link,int frame) {
    u8 *cam=active_camera(p);
    float x=AT(float,link,0x24),y=AT(float,link,0x28)-s->depth,z=AT(float,link,0x2c);
    int shake=frame==3 ? -13 : frame==6 ? 8 : 0;
    int tilt=frame<24 ? frame : 24;
    AT(s16,cam,0x142)=0x0a; // FREE0 takes its eye and target from the caller.
    AT(s16,cam,0x144)=0;
    AT(s16,cam,0x15a)=frame<0?0:frame<12?shake*48:-300;
    AT(float,cam,0x50)=x; AT(float,cam,0x54)=y+flt(38);
    AT(float,cam,0x58)=z;
    AT(float,cam,0x5c)=AT(float,cam,0x74)=x+s->cameraX+flt(shake);
    AT(float,cam,0x60)=AT(float,cam,0x78)=y+flt(52-tilt*5);
    AT(float,cam,0x64)=AT(float,cam,0x7c)=z+s->cameraZ;
    MODEL_Y(link)=s->originalOffset-s->depth/s->scale;
}

void init(u8 *a,u8 *p) {
    Fall *s=FALL(a);
    s->walking=s->falling=s->committed=s->muted=0;
    s->delay=38+random_seed(p)%95;
}

void destroy(u8 *a,u8 *p) {
    Fall *s=FALL(a);
    u8 *link=PLAYER;
    if(link && s->falling && !s->committed)MODEL_Y(link)=s->originalOffset;
    if(s->muted)freeze_audio(s,0);
}

void update(u8 *a,u8 *p) {
    Fall *s=FALL(a);
    u8 *link=PLAYER;
    if(!link || AT(u8,SAVE,5))return;
    if(s->committed){
        fall_camera(s,p,link,FALL_FRAMES);
        return;
    }
    if(s->falling){
        if(TRANSITION){
            u8 *cam=active_camera(p);
            AT(s16,cam,0x142)=s->setting;
            AT(s16,cam,0x144)=s->mode;
            AT(s16,cam,0x15a)=s->roll;
            AT(s16,cam,0x15e)=0;
            MODEL_Y(link)=s->originalOffset;
            s->falling=0;
            if(s->muted)freeze_audio(s,0);
            return;
        }
        int frame=++s->falling-HOLD_FRAMES;
        if(frame<=0){
            // Preserve the last normal camera and player pose during the hold.
            AT(u16,link,0x118)=2;
            return;
        }
        // Drop the model and camera together while the field keeps its real
        // collision position. The native void-out never races the transition.
        int acceleration=frame<26?frame:26;
        s->depth+=flt(3+acceleration);
        fall_camera(s,p,link,frame);
        if(frame==2){
            AT(u8,p,0x170e9)=1;
            AT(u8,p,0x170ea)=215;
            AT(u8,p,0x170eb)=235;
            AT(u8,p,0x170ec)=249;
            AT(u8,p,0x170ed)=50;
        }
        if(frame<FALL_FRAMES)return;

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
    u8 *cam=active_camera(p);
    float dx=AT(float,cam,0x5c)-AT(float,link,0x24);
    float dz=AT(float,cam,0x64)-AT(float,link,0x2c);
    float length=rootf(dx*dx+dz*dz);
    s->cameraX=length>flt(1)?dx*flt(188)/length:flt(0);
    s->cameraZ=length>flt(1)?dz*flt(188)/length:flt(-188);
    s->setting=AT(s16,cam,0x142);
    s->mode=AT(s16,cam,0x144);
    s->roll=AT(s16,cam,0x15a);
    s->scale=AT(float,link,0x5c);
    if(s->scale<flt(1)/flt(1000))s->scale=flt(1)/flt(100);
    s->depth=flt(0);
    s->originalOffset=MODEL_Y(link);
    s->falling=1;
    AT(u16,link,0x118)=2;
    AT(s16,cam,0x142)=0x0a;
    AT(s16,cam,0x144)=0;
    freeze_audio(s,1);
}
