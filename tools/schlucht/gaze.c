/* One room-local actor. All eyes share two display lists, each instance has
 * two matrix buffers so the RSP can finish the previous frame independently. */
#include "../doctor/runtime.h"
typedef struct { s16 x,y,z,r; u32 color; } Eye;
typedef struct { u32 nearDL, farDL, count; Eye eyes[]; } Bank;
typedef struct { u32 tick, page; float x,y,z; } Look;
typedef struct { u32 op,arg; } Cmd;
#define LOOK(a) ((Look*)((a)+0x148))
#define POOL 0x170
INLINE void put(Cmd **g,u32 op,u32 arg) {
    (*g)->op=op; (*g)->arg=arg; (*g)++;
}
INLINE void set(s16 *m,int index,float v) {
    int n = integer(v*flt(65536));
    m[index] = n>>16;
    m[index+16] = n;
}
/* Rounded, continuous periodic drift, with a different period per eye. */
INLINE float drift(u32 phase) {
    int d = (phase & 511)-256;
    int a = (phase & 512) ? -1 : 1;
    return flt(a*(65536-d*d))/flt(65536);
}
#ifdef ENCOUNTER
#include "ending.h"
#endif
void init(u8 *a,u8 *play,Bank *bank) {
    Look *s=LOOK(a);
    s->tick=s->page=0;
#ifdef ENCOUNTER
    for(int i=0;i<sizeof(Ending)/4;i++) ((u32*)ENDING(a))[i]=0;
    // The visible Link double shares its target with this room actor.
    AT(u32,a,4)|=1;
    AT(u8,a,0x1f)=3;
    AT(u8,a,0x11f)=255;
    AT(float,a,0x24)=AT(float,a,0x3c)=flt(-37);
    AT(float,a,0x28)=flt(0);
    AT(float,a,0x40)=flt(53);
    AT(float,a,0x2c)=AT(float,a,0x44)=flt(CAST(bank)->cast[4].z);
#endif
    s->x=s->y=s->z=flt(0);
}
void destroy(u8 *a,u8 *play,Bank *bank) {
#ifdef ENCOUNTER
    musicend(ENDING(a));
    revive(ENDING(a));
#endif
}
void update(u8 *a,u8 *play,Bank *bank) {
    u8 *link=(u8*)AT(u8*,play,0x1ccc);
    if(!link)return;
    Look *s=LOOK(a);
    float n=flt(s->tick ? 8 : 1);
    s->x+=(AT(float,link,0x24)-s->x)/n;
    s->y+=(AT(float,link,0x28)+flt(40)-s->y)/n;
    s->z+=(AT(float,link,0x2c)-s->z)/n;
    s->tick++;
#ifdef ENCOUNTER
    encounter(a,play,link,bank);
#endif
}
void draw(u8 *a,u8 *play,Bank *bank) {
    Look *s=LOOK(a);
    if(!s->tick)return;
    u8 *gfx=(u8*)AT(u8*,play,0);
    Cmd **head=(Cmd**)(gfx+0x2b0);
    FN(void(*)(void*),0x8012c73c)(gfx);
    put(head,0xdb06002c,(u32)bank&0x1fffffff);
    put(head,0xe7000000,0);
    put(head,0xd7000000,0);
    put(head,0xe3000a01,0x00100000);
    put(head,0xe200001c,0xc8112078);
    put(head,0xd9c0f9ff,0x00210005);
    put(head,0xf8000000,0x000000ff);
    s->page^=1;
    int pushed=0;
    for(u32 j=0;j<bank->count;j++) {
        Eye *e=bank->eyes+j;
        float z=flt(e->z)+drift(s->tick*3+j*83)*flt(14);
        float dz=s->z-z;
        if(absf(dz)>flt(5200+e->r))continue;
        float x=flt(e->x)+drift(s->tick*(3+(j%4))+j*247)*flt(18);
        float y=flt(e->y)+drift(s->tick*(6+(j%5))+j*409)*flt(26+(j%3)*7);
        float dx=s->x-x,dy=s->y-y;
        // A few of the smaller eyes momentarily fix on points beside Link.
        if(j%3==1)dx+=drift(s->tick*5+217*j)*flt(120);
        float distance=rootf(dx*dx+dy*dy+dz*dz);
        float nx=dx/distance,ny=dy/distance,nz=dz/distance;
        float yz=rootf(ny*ny+nz*nz);
        float scale=flt(e->r)/flt(1024);
        float q=scale/yz;
        s16 *m=(s16*)(a+POOL+64*(bank->count*s->page+j));
        for(int k=0;k<16;k++)((u32*)m)[k]=0;
        // Fixed horizontal tangent, no singularity when passing under an eye.
        set(m,0,yz*scale); set(m,1,-nx*ny*q); set(m,2,-nx*nz*q);
        set(m,5,nz*q); set(m,6,-ny*q);
        set(m,8,nx*scale); set(m,9,ny*scale); set(m,10,nz*scale);
        set(m,12,x); set(m,13,y); set(m,14,z); m[15]=1;
        put(head,pushed?0xda380003:0xda380002,(u32)m&0x1fffffff);
        pushed=1;
        put(head,0xe7000000,0);
        put(head,0xfa000000,e->color);
        put(head,0xde000000,flt(e->r*29)>distance ? bank->nearDL : bank->farDL);
    }
    if(pushed)put(head,0xd8380002,64);
#ifdef ENCOUNTER
    figures(a,play,bank,head);
#endif
    put(head,0xe7000000,0);
    put(head,0xdb06002c,AT(u32,(u8*)0x801efa00,44));
    FN(void(*)(void*),0x8012c73c)(gfx);
}
