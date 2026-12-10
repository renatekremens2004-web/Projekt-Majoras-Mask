#include "../doctor/runtime.h"

enum { TENTACLE_FRAMES = 16, RAAB = 8, SQUID = 9, REMAINS = 10 };

typedef struct {
    u32 tentacles[TENTACLE_FRAMES];
    u32 raab, squid, skeleton, bones;
    u32 text;
    u8 script[6];
    u8 pad[2];
    u32 musicRom, musicSize;
} RoomModels;

/* A private room-only mapping. Restore the original Milk Bar alias on exit. */
#define SEQT ((u8*)(0x800a5fe0+0x132ef0+86*16))
#define FONTT ((u8*)(0x800a5fe0+0x132cd0))
void init(u8 *actor, u8 *play, RoomModels *models) {
    AT(u8,actor,0x15e)=0;
    if(AT(s16,actor,0x1c)==0&&models->musicSize){
        for(int j=0;j<4;j++)AT(u32,actor,0x14c+j*4)=AT(u32,SEQT,j*4);
        AT(u16,actor,0x15c)=AT(u16,FONTT,86*2);
        AT(u32,SEQT,0)=models->musicRom;AT(u32,SEQT,4)=models->musicSize;
        AT(u32,SEQT,8)=0x02020000;AT(u32,SEQT,12)=0;
        AT(u16,FONTT,86*2)=AT(u16,FONTT,104*2);AT(u8,actor,0x15e)=1;
    }
    AT(float, actor, 0x58) = AT(float, actor, 0x5c) = AT(float, actor, 0x60) = flt(1);
}

void destroy(u8 *actor, u8 *play, RoomModels *models) {
    if(AT(s16,actor,0x1c)==0&&AT(u8,actor,0x15e)){
        for(int j=0;j<4;j++)AT(u32,SEQT,j*4)=AT(u32,actor,0x14c+j*4);
        AT(u16,FONTT,86*2)=AT(u16,actor,0x15c);AT(u8,actor,0x15e)=0;
    }
}
void update(u8 *actor, u8 *play, RoomModels *models) {
    if (AT(s16, actor, 0x1c) != RAAB) {
        return;
    }
    if (AT(int, SAVE, 0x18) != 1) {
        AT(u32, actor, 4) &= ~9u;
        return;
    }
    AT(u32, actor, 4) |= 9u;
    AT(float, actor, 0x3c) = AT(float, actor, 0x24);
    AT(float, actor, 0x40) = AT(float, actor, 0x28) + flt(55);
    AT(float, actor, 0x44) = AT(float, actor, 0x2c);
    if (AT(int, actor, 0x144)) {
        if (FN(int (*)(void *, void *, void *, void *, void *), 0x8010bd58)(
                actor, play, models->script, 0, actor+0x148)) {
            AT(int, actor, 0x144) = 0;
            AT(int, actor, 0x148) = 0;
        }
    } else if (FN(int (*)(void *, void *), 0x800b8254)(actor, play)) {
        AT(int, actor, 0x144) = 1;
    } else {
        AT(u16, actor, 0x116) = models->text;
        FN(int (*)(void *, void *, float, int), 0x800b8364)(actor, play, flt(85), 0);
    }
}

void draw(u8 *actor, u8 *play, RoomModels *models) {
    int role = AT(s16, actor, 0x1c);
    int day = AT(int, SAVE, 0x18);
    u32 display = 0;
    if (role < RAAB) {
        u32 tick = AT(u32, play, 0x18840);
        display = models->tentacles[(tick / 2 + role * 5) & (TENTACLE_FRAMES - 1)];
    } else if (role == RAAB && day == 1) {
        display = models->raab;
    } else if (role == SQUID && day == 1) {
        display = models->squid;
    } else if (role == REMAINS && day >= 2) {
        display = day == 2 ? models->skeleton : models->bones;
    }
    if (display) {
        FN(void (*)(void *, u32), 0x800bdd44)(play, display);
    }
}
