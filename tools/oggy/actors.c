#include "../doctor/runtime.h"

typedef struct {
    u32 meshOffset;
    u32 displayList;
    u32 vertexCount;
    u32 verticesOffset;
    u32 posesOffset;
} Models;

typedef struct {
    u32 command;
    u32 value;
} Gfx;

INLINE void emit(Gfx **head, u32 command, u32 value) {
    (*head)->command = command;
    (*head)->value = value;
    ++*head;
}

INLINE void drawMesh(u8 *play, Models *models, int frame) {
    u8 *gfx = *(u8 **)play;
    Gfx **head = (Gfx **)(gfx + 0x2b0);
    Gfx **tail = (Gfx **)(gfx + 0x2b4);
    u8 *mesh = (u8 *)models + models->meshOffset;
    u32 *base = (u32 *)(mesh + models->verticesOffset);
    u32 *vertices = base;
    if (models->vertexCount) {
        u32 bytes = models->vertexCount * 16;
        if ((u32)*tail > (u32)*head + bytes + 3072) {
            vertices = (u32 *)((u8 *)*tail - bytes);
            *tail = (Gfx *)vertices;
            s8 *change = (s8 *)(mesh + models->posesOffset + frame * models->vertexCount * 3);
            for (u32 i = 0; i < models->vertexCount; ++i) {
                u32 offset = i * 4;
                vertices[offset] = base[offset];
                vertices[offset + 1] = base[offset + 1];
                vertices[offset + 2] = base[offset + 2];
                vertices[offset + 3] = base[offset + 3];
                s16 *position = (s16 *)(vertices + offset);
                for (int axis = 0; axis < 3; ++axis) {
                    position[axis] += *change++ * 32;
                }
            }
        }
        emit(head, 0xdb060030, (u32)vertices & 0x1fffffff);
    }
    emit(head, 0xdb06002c, (u32)mesh & 0x1fffffff);
    FN(void (*)(void *, u32), 0x800bdd44)(play, models->displayList);
    emit(head, 0xdb06002c, AT(u32, (u8 *)0x801efa00, 0x2c));
    if (models->vertexCount) {
        emit(head, 0xdb060030, AT(u32, (u8 *)0x801efa00, 0x30));
    }
}

void oggyDraw(u8 *actor, u8 *play, Models *models) {
    int animation = AT(int, actor, 0x4ac);
    u32 ticks = AT(u32, play, 0x18840);
    int frame = 8;
    if (animation == 5 || animation == 6) {
        frame = ticks & 7;
    } else if (animation == 19 || animation == 1) {
        frame = 9;
    }

    // Feed the original eating action with Oggy's mouth position.
    float mouth[3] = { flt(0), flt(4020), flt(1730) };
    FN(void (*)(void *, void *), 0x80182b28)(mouth, actor + 0x4b4);
    AT(float, actor, 0x4c0) = flt(1);
    AT(float, actor, 0x4c4) = flt(5);
    AT(float, actor, 0x4c8) = flt(1);
    AT(float, actor, 0x4cc) = flt(-1);
    AT(float, actor, 0x4d0) = flt(5);
    AT(float, actor, 0x4d4) = flt(1);

    drawMesh(play, models, frame);
}

void chickenDraw(u8 *actor, u8 *play, Models *models) {
    s16 roll = AT(s16, actor, 0x190);
    if (roll) {
        s16 yawDelta = (s16)(AT(s16, actor, 0x32) - AT(s16, actor, 0xbe));
        FN(void (*)(s16, int), 0x80181a3c)(yawDelta, 1);
        FN(void (*)(s16, int), 0x80181508)(roll, 1);
        FN(void (*)(s16, int), 0x80181a3c)(-yawDelta, 1);
    }
    drawMesh(play, models, 0);
}
