#include "../doctor/runtime.h"

enum Role { SETH, TERMINAL, FLY, POD_A, POD_B, CORPSE };
enum Stage {
    AVAILABLE, APPROACH_LIVE, APPROACH_CLEAR, SEALED_LIVE, SEALED_CLEAR,
    WARP_LIVE, WARP_CLEAR, FAILED, SUCCEEDED, REWARDED, FAILURE_SEEN
};
enum Script { INTRO, SUCCESS, THANKS, TATL, SCRIPTS };

enum {
    ENTRY_TICK = 184,
    SEALED_TICK = ENTRY_TICK + 38,
    WARP_END = 124,
    FIRST_WALK_TICK = 78,
    DOOR_OPEN_TICK = ENTRY_TICK - 54,
    DOOR_CLOSE_TICK = ENTRY_TICK + 16,
    STAGE_SHIFT = 24,
    APPROVED = 1u << 28,
    AUTO_TALK = 1u << 16,
    ATTENTION = 1,
    COLLIDER = 0x170,
};

typedef struct {
    u32 seth[7], fly[5], pod[13], corpse;
    u32 script[SCRIPTS];
    u16 text[SCRIPTS];
    u16 terminalText, pad;
    u8 collider[44];
} QuestInfo;

#define RoleOf(a) AT(s16, a, 0x1c)
#define Flags(a) AT(u32, a, 4)
#define X(a) AT(float, a, 0x24)
#define Y(a) AT(float, a, 0x28)
#define Z(a) AT(float, a, 0x2c)
#define Yaw(a) AT(s16, a, 0xbe)
#define Tick(a) AT(int, a, 0x144)
#define ScriptPos(a) AT(int, a, 0x148)
#define Talking(a) AT(int, a, 0x14c)
#define Welcomed(a) AT(int, a, 0x150)
#define OldCam(a) AT(s16, a, 0x154)
#define OldBg(a) AT(s16, a, 0x156)
#define OldCamFlags(a) AT(u16, a, 0x158)
#define HasCamera(a) AT(int, a, 0x15c)
#define Shadow(a) AT(u32, a, 0xc8)
#define Switches(p) AT(u32, p, 0x1e5c)
#define CycleSwitches(scene) AT(u32, SAVE, 0x3f68 + (scene) * 0x14 + 8)

INLINE int stage(u8 *play) {
    return (Switches(play) >> STAGE_SHIFT) & 15;
}

INLINE void saveStage(u8 *play, int value) {
    u32 mask = 15u << STAGE_SHIFT;
    u32 bits = (u32)value << STAGE_SHIFT;
    Switches(play) = (Switches(play) & ~mask) | bits;
    CycleSwitches(0x31) = (CycleSwitches(0x31) & ~mask) | bits;
    CycleSwitches(0x3a) = (CycleSwitches(0x3a) & ~mask) | bits;
}

INLINE u8 *findActor(u8 *play, int role) {
    for (u8 *actor = AT(u8 *, play, 0x1ce4); actor; actor = AT(u8 *, actor, 0x12c)) {
        if (AT(s16, actor, 0) == 0x30 && RoleOf(actor) == role) {
            return actor;
        }
    }
    return 0;
}

INLINE int isApproaching(int state) {
    return state == APPROACH_LIVE || state == APPROACH_CLEAR;
}

INLINE int isSealed(int state) {
    return state == SEALED_LIVE || state == SEALED_CLEAR;
}

INLINE int isWarping(int state) {
    return state == WARP_LIVE || state == WARP_CLEAR;
}

INLINE void sfx(u8 *actor, u16 sound) {
    AT(u16, actor, 0x50) = sound;
}

INLINE void focus(u8 *actor, int height) {
    AT(float, actor, 0x3c) = X(actor);
    AT(float, actor, 0x40) = Y(actor) + flt(height);
    AT(float, actor, 0x44) = Z(actor);
}

INLINE void setPosition(u8 *actor, int x, int y, int z) {
    X(actor) = flt(x);
    Y(actor) = flt(y);
    Z(actor) = flt(z);
}

INLINE int lerp(int from, int to, int tick, int duration) {
    if (tick <= 0) {
        return from;
    }
    if (tick >= duration) {
        return to;
    }
    return from + (to - from) * tick / duration;
}

INLINE int usable(u8 *play) {
    return !FN(int (*)(void *), 0x80123894)(play) && AT(u8, play, 0x18875) == 0;
}

INLINE int accepted(u8 *actor, u8 *play) {
    return FN(int (*)(void *, void *), 0x800b8254)(actor, play);
}

INLINE void offer(u8 *actor, u8 *play, int radius, int automatic) {
    if (automatic) {
        Flags(actor) |= AUTO_TALK;
    } else {
        Flags(actor) &= ~AUTO_TALK;
    }
    FN(int (*)(void *, void *, float, int), 0x800b8364)(actor, play, flt(radius), 0);
}

INLINE void setPlayerAction(u8 *play, u8 *actor, int action) {
    FN(int (*)(void *, void *, int), 0x800b6fd8)(play, actor, action);
}

INLINE void cutscene(u8 *actor, u8 *play, int tick) {
    u8 *camera = AT(u8 *, play, 0x800);
    if (!HasCamera(actor)) {
        setPlayerAction(play, actor, 7);
        OldCam(actor) = AT(s16, camera, 0x142);
        OldBg(actor) = AT(s16, camera, 0x148);
        OldCamFlags(actor) = AT(u16, camera, 0x14c);
        AT(u16, camera, 0x14a) &= ~1;
        FN(int (*)(void *, int), 0x800df888)(camera, 10);
        AT(s16, camera, 0x148) = -1;
        AT(u16, camera, 0x14c) |= 1 | (1 << 10);
        HasCamera(actor) = 1;
    }

    AT(float, camera, 0x50) = flt(lerp(-61, 110, tick - 30, 37));
    AT(float, camera, 0x54) = flt(53);
    AT(float, camera, 0x58) = flt(lerp(-56, -28, tick - 44, 49));
    AT(float, camera, 0x5c) = AT(float, camera, 0x74) = flt(lerp(11, 45, tick - 17, 81));
    AT(float, camera, 0x60) = AT(float, camera, 0x78) = flt(91);
    AT(float, camera, 0x64) = AT(float, camera, 0x7c) = flt(lerp(112, 132, tick - 36, 68));

    int white = 0;
    if (tick >= 14 && tick <= 32) {
        white = tick <= 20 ? (tick - 14) * 16 : (32 - tick) * 8;
    } else if (tick >= 49 && tick <= 69) {
        white = tick <= 55 ? (tick - 49) * 20 : (69 - tick) * 8;
    }
    AT(u8, play, 0x170e9) = white > 0;
    AT(u8, play, 0x170ea) = 179;
    AT(u8, play, 0x170eb) = 222;
    AT(u8, play, 0x170ec) = 255;
    AT(u8, play, 0x170ed) = white;

    if (tick == 13) {
        sfx(actor, 0x2847);
    } else if (tick == 20) {
        sfx(actor, 0x28a6);
    } else if (tick == 54) {
        sfx(actor, 0x28a7);
    } else if (tick == 81 && stage(play) == WARP_LIVE) {
        sfx(actor, 0x2837);
    }
}

INLINE void closeCutscene(u8 *actor, u8 *play) {
    if (HasCamera(actor)) {
        u8 *camera = AT(u8 *, play, 0x800);
        AT(u16, camera, 0x14a) &= ~1u;
        FN(int (*)(void *, int), 0x800df888)(camera, OldCam(actor));
        AT(s16, camera, 0x148) = OldBg(actor);
        AT(u16, camera, 0x14c) = OldCamFlags(actor);
        AT(u8, play, 0x170e9) = 0;
        setPlayerAction(play, actor, 6);
        HasCamera(actor) = 0;
    }
}

INLINE void updateTalk(u8 *actor, u8 *play, QuestInfo *info, int script, int automatic) {
    if (Talking(actor) == script + 1) {
        u8 *commands = (u8 *)info + info->script[script];
        if (script == INTRO && AT(u16, play, 0x16810) == info->text[INTRO] + 1) {
            AT(float, play, 0x169a4) = flt(5) / flt(8);
        }
        if (FN(int (*)(void *, void *, void *, void *, void *), 0x8010bd58)(
                actor, play, commands, 0, actor + 0x148)) {
            Talking(actor) = ScriptPos(actor) = 0;
            if (script == INTRO && (Switches(play) & APPROVED)) {
                Switches(play) &= ~APPROVED;
                saveStage(play, APPROACH_LIVE);
                Tick(actor) = 0;
            } else if (script == SUCCESS) {
                sfx(actor, 0x4803);
                saveStage(play, REWARDED);
            } else if (script == TATL) {
                saveStage(play, FAILURE_SEEN);
            }
        }
        return;
    }
    if (accepted(actor, play)) {
        Welcomed(actor) = 1;
        Flags(actor) &= ~AUTO_TALK;
        Talking(actor) = script + 1;
        ScriptPos(actor) = 0;
    } else if (usable(play)) {
        AT(u16, actor, 0x116) = info->text[script];
        offer(actor, play, automatic ? 290 : 95, automatic);
    }
}

void init(u8 *actor, u8 *play, QuestInfo *info) {
    int role = RoleOf(actor);
    float scale = role == FLY ? flt(1) / flt(8) : role == CORPSE ? flt(1) / flt(16) : flt(1);
    AT(float, actor, 0x58) = AT(float, actor, 0x5c) = AT(float, actor, 0x60) = scale;
    AT(s8, actor, 0x1f) = 1;
    if (role == SETH) {
        FN(void (*)(void *, float, void *, float), 0x800b3b14)(
            actor + 0xbc, flt(0), (void *)0x800b3f30, flt(15));
        if (isSealed(stage(play))) {
            Tick(actor) = SEALED_TICK;
        }
    } else if (role == FLY) {
        FN(int (*)(void *, void *, void *, void *), 0x800e1134)(play, actor + COLLIDER, actor, info->collider);
    }
}

void destroy(u8 *actor, u8 *play, QuestInfo *info) {
    if (RoleOf(actor) == FLY) {
        FN(void (*)(void *, void *), 0x800e0fac)(play, actor + COLLIDER);
    }
    if (RoleOf(actor) == SETH) {
        closeCutscene(actor, play);
    }
}

void update(u8 *actor, u8 *play, QuestInfo *info) {
    int state = stage(play);
    int role = RoleOf(actor);
    if (role == SETH) {
        int tick = Tick(actor);
        if (state == AVAILABLE) {
            setPosition(actor, -95, 0, 80);
            Yaw(actor) = 0;
            focus(actor, 52);
            Flags(actor) |= ATTENTION;
            updateTalk(actor, play, info, INTRO, !Welcomed(actor));
        } else if (isApproaching(state) || isSealed(state)) {
            ++Tick(actor);
            Flags(actor) &= ~(AUTO_TALK | ATTENTION);
            int z = tick < ENTRY_TICK
                        ? lerp(80, -5, tick - FIRST_WALK_TICK, ENTRY_TICK - FIRST_WALK_TICK)
                        : lerp(-5, -58, tick - ENTRY_TICK, 23);
            setPosition(actor, lerp(-95, -72, tick - FIRST_WALK_TICK, 36), 0, z);
            Yaw(actor) = tick < FIRST_WALK_TICK ? 0 : -32768;
            if (state == APPROACH_LIVE && tick >= ENTRY_TICK) {
                u8 *fly = findActor(play, FLY);
                int hit = fly && (AT(u8, fly, COLLIDER + 0x11) & 2);
                saveStage(play, hit ? SEALED_CLEAR : SEALED_LIVE);
            } else if (state == APPROACH_CLEAR && tick >= ENTRY_TICK) {
                saveStage(play, SEALED_CLEAR);
            }
        } else if (isWarping(state)) {
            ++Tick(actor);
            setPosition(actor, 118, 0, lerp(-55, 39, tick - 68, 43));
            Yaw(actor) = 0;
            if (tick == 8) {
                u8 close[] = {18, 16};
                int pos = 0;
                u8 *terminal = findActor(play, TERMINAL);
                // Player's Talk action must finish before the camera takes over.
                // The terminal message has finished opening at this point.
                setPlayerAction(play, actor, 7);
                FN(int (*)(void *, void *, void *, void *, void *), 0x8010bd58)(
                    terminal ? terminal : actor, play, close, 0, &pos);
            }
            if (tick >= 12) {
                cutscene(actor, play, tick);
            }
            if (tick >= WARP_END) {
                closeCutscene(actor, play);
                saveStage(play, state == WARP_LIVE ? FAILED : SUCCEEDED);
            }
        } else if (state == SUCCEEDED || state == REWARDED) {
            setPosition(actor, 118, 0, 39);
            focus(actor, 52);
            Flags(actor) |= ATTENTION;
            updateTalk(actor, play, info, state == SUCCEEDED ? SUCCESS : THANKS, state == SUCCEEDED);
        }
        Shadow(actor) = (state == AVAILABLE || isApproaching(state) ||
                         (isSealed(state) && tick < ENTRY_TICK + 19) ||
                         state == SUCCEEDED || state == REWARDED || (state == WARP_CLEAR && tick >= 68))
                        ? 0x800b3f30 : 0;
        return;
    }

    u8 *seth = findActor(play, SETH);
    if (!seth) {
        return;
    }
    int tick = Tick(seth);
    if (role == TERMINAL) {
        if (isSealed(state) && tick >= SEALED_TICK) {
            focus(actor, 50);
            Flags(actor) |= ATTENTION;
            if (accepted(actor, play)) {
                u8 open[] = {14, info->terminalText >> 8, info->terminalText & 255, 16};
                ScriptPos(actor) = 0;
                FN(int (*)(void *, void *, void *, void *, void *), 0x8010bd58)(
                    actor, play, open, 0, actor + 0x148);
                Tick(seth) = 0;
                saveStage(play, state == SEALED_LIVE ? WARP_LIVE : WARP_CLEAR);
                sfx(actor, 0x289e);
            } else if (usable(play)) {
                AT(u16, actor, 0x116) = info->terminalText;
                offer(actor, play, 65, 0);
            }
        } else {
            Flags(actor) &= ~ATTENTION;
        }
    } else if (role == FLY) {
        if (state == APPROACH_LIVE) {
            if (AT(u8, actor, COLLIDER + 0x11) & 2) {
                sfx(actor, 0x38a3);
                saveStage(play, APPROACH_CLEAR);
                Flags(actor) &= ~ATTENTION;
                return;
            }
            int loop = tick % 140;
            int x = loop < 72 ? lerp(-52, 89, loop - 16, 51) : lerp(89, -52, loop - 83, 55);
            int z = loop < 72 ? lerp(105, 56, loop - 16, 51) : lerp(56, 105, loop - 83, 55);
            int bob = tick % 32;
            int y = bob < 16 ? lerp(33, 45, bob, 16) : lerp(45, 33, bob - 16, 16);
            if (tick >= 142) {
                x = lerp(-52, -72, tick - 142, ENTRY_TICK - 142);
                y = lerp(43, 48, tick - 142, ENTRY_TICK - 142);
                z = lerp(105, -25, tick - 142, ENTRY_TICK - 142);
            }
            setPosition(actor, x, y, z);
            Yaw(actor) = tick >= 142 ? -32768 : loop < 72 ? 16384 : -16384;
            focus(actor, 0);
            Flags(actor) |= ATTENTION;
            if (tick % 23 == 0) {
                sfx(actor, 0x384a);
            }
            FN(void (*)(void *, void *), 0x800e7bb8)(actor, actor + COLLIDER);
            FN(int (*)(void *, void *, void *), 0x800e2500)(play, play + 0x18884, actor + COLLIDER);
        } else {
            Flags(actor) &= ~ATTENTION;
        }
    } else if (role == POD_A) {
        if (isApproaching(state) && tick == DOOR_OPEN_TICK) {
            sfx(actor, 0x2859);
        } else if (isSealed(state) && tick == SEALED_TICK - 2) {
            sfx(actor, 0x285a);
        }
    } else if (role == POD_B && isWarping(state) && tick == 58) {
        sfx(actor, 0x2859);
    } else if (role == CORPSE) {
        if (state == WARP_LIVE || state == FAILED || state == FAILURE_SEEN) {
            int fall = state == WARP_LIVE ? tick - 74 : 32;
            setPosition(actor, 118, lerp(33, 0, fall * fall, 32 * 32), lerp(-51, 42, fall, 32));
            focus(actor, 22);
            if (state == FAILED) {
                updateTalk(actor, play, info, TATL, 1);
            }
        }
    }
}

void draw(u8 *actor, u8 *play, QuestInfo *info) {
    int role = RoleOf(actor);
    int state = stage(play);
    u8 *seth = role == SETH ? actor : findActor(play, SETH);
    if (!seth) {
        return;
    }
    int tick = Tick(seth);
    u32 model = 0;
    if (role == SETH) {
        int pose = 0;
        if ((isApproaching(state) && tick >= FIRST_WALK_TICK) ||
            (isSealed(state) && tick < ENTRY_TICK + 19)) {
            pose = 1 + (tick - FIRST_WALK_TICK) / 3 % 6;
        } else if (state == WARP_CLEAR && tick >= 68 && tick < 111) {
            pose = 1 + (tick - 68) / 3 % 6;
        }
        if (state == AVAILABLE || isApproaching(state) || (isSealed(state) && tick < ENTRY_TICK + 19) || state == SUCCEEDED ||
            state == REWARDED || (state == WARP_CLEAR && tick >= 68)) {
            model = info->seth[pose];
        }
    } else if (role == POD_A) {
        int open = isApproaching(state) ? lerp(0, 12, tick - DOOR_OPEN_TICK, 31) : 0;
        if (isSealed(state)) {
            open = lerp(12, 0, tick - DOOR_CLOSE_TICK, SEALED_TICK - DOOR_CLOSE_TICK);
        }
        model = info->pod[open];
    } else if (role == POD_B) {
        int open = isWarping(state) ? lerp(0, 12, tick - 58, 20) : state >= FAILED ? 12 : 0;
        model = info->pod[open];
    } else if (role == FLY && state == APPROACH_LIVE) {
        FN(void (*)(void *, u32), 0x800bdd44)(play, info->fly[0]);
        model = info->fly[1 + (tick & 3)];
    } else if (role == CORPSE && ((state == WARP_LIVE && tick >= 74) ||
                                state == FAILED || state == FAILURE_SEEN)) {
        model = info->corpse;
    }
    if (model) {
        FN(void (*)(void *, u32), 0x800bdd44)(play, model);
    }
}
