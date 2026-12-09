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
    A_OPEN_DURATION = 31,
    DOOR_CLOSE_TICK = ENTRY_TICK + 16,
    POD_OPEN_POSE = 22,
    TRANSFER_TICK = 39,
    RECEIVE_TICK = 57,
    POD_B_OPEN_TICK = 66,
    B_OPEN_DURATION = 20,
    POD_B_EXIT_TICK = 79,
    CORPSE_FALL_TICK = POD_B_EXIT_TICK + 6,
    CORPSE_FALL_DURATION = 25,
    STAGE_SHIFT = 24,
    APPROVED = 1u << 28,
    AUTO_TALK = 1u << 16,
    ATTENTION = 1,
    COLLIDER = 0x170,
    FLY_BUZZ = 0x384a,
};

typedef struct {
    u32 seth[7], fly[5], pod[POD_OPEN_POSE + 1], corpse;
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
#define OldFov(a) AT(float, a, 0x160)
#define OldAmbient(a, i) AT(s16, a, 0x164 + (i) * 2)
#define FlyBuzzing(a) AT(u8, a, 0x16b)
#define MotorMoving(a) AT(u8, a, 0x16a)
#define MotorOrChargeGain(a) AT(float, a, 0x16c)
#define ChargePitch(a) AT(float, a, 0x19c)
#define TransientGain(a) AT(float, a, 0x1a0)
#define StopGain(a) AT(float, a, 0x1a4)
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
    AT(u8, actor, 0x39) |= 1; // Route the sound through Actor_PlaySfx at this actor.
}

INLINE void stopFlyBuzz(u8 *actor) {
    if (FlyBuzzing(actor)) {
        // PAL Rev. 1 AudioSfx_StopByPosAndId also cancels queued requests.
        FN(void (*)(void *, u16), 0x801a81e8)(actor + 0xec, FLY_BUZZ);
        FlyBuzzing(actor) = 0;
    }
}

INLINE void mixedSfx(u8 *actor, u16 sound, float *pitch, float *gain) {
    // AudioSfx_PlaySfx reads the gain until the sound ends. Use actor storage
    // so the hum, movement and one-shot sounds can be mixed independently.
    FN(void (*)(u16, void *, int, float *, float *, void *), 0x801a6bbc)(
        sound, actor + 0xec, 4, pitch, gain, (void *)0x801d3de8);
}

INLINE void transientSfx(u8 *actor, u16 sound, int gain) {
    TransientGain(actor) = flt(gain) / flt(100);
    mixedSfx(actor, sound, (float *)0x801d3de0, &TransientGain(actor));
}

INLINE void doorSfx(u8 *actor, int moving, int latching) {
    if (moving) {
        MotorOrChargeGain(actor) = flt(43) / flt(100);
        mixedSfx(actor, 0x2036, (float *)0x801d3de0, &MotorOrChargeGain(actor)); // Metal slide loop
    } else if (MotorMoving(actor)) {
        StopGain(actor) = flt(latching ? 72 : 54) / flt(100);
        mixedSfx(actor, 0x2837, (float *)0x801d3de0, &StopGain(actor)); // Metal stop
    }
    MotorMoving(actor) = moving;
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

INLINE float phase(int tick, int duration) {
    if (tick <= 0) {
        return flt(0);
    }
    if (tick >= duration) {
        return flt(1);
    }
    return flt(tick) / flt(duration);
}

INLINE float eased(int from, int to, int tick, int duration) {
    float t = phase(tick, duration);
    return flt(from) + flt(to - from) * t * t * (flt(3) - flt(2) * t);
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

INLINE void lightning(u8 *play, int x, int y, int z, int scale, int yaw, int branches, int fault) {
    float pos[3] = {flt(x), flt(y), flt(z)};
    u32 white = fault ? 0xFFF0FDFF : 0xF1FCFFFF;
    u32 glow = fault ? 0xDC3FBDFF : 0x3B96FFFF;
    // PAL Rev. 1 EffectSsLightning_Spawn. The engine owns and expires the sprites.
    FN(void (*)(void *, void *, void *, void *, int, int, int, int), 0x800b2538)(
        play, pos, &white, &glow, scale, yaw, 7, branches);
}

typedef struct {
    float pos[3], velocity[3], accel[3];
    u32 primary, environment;
    s16 alphaStep, scale;
    int life;
    s16 rotSpeed, yaw;
    u8 mode;
} SparkleInit;

_Static_assert(sizeof(SparkleInit) == 0x3c, "Kirakira effect parameter size");

INLINE void sparkles(u8 *play, int center, int height, int spread, int tick, int fault) {
    SparkleInit spark;
    spark.primary = fault ? 0xFFE0ECFF : 0xE7FBFFFF;
    spark.environment = fault ? 0xC653A5D0 : 0x64A7FFD0;
    spark.alphaStep = -30;
    spark.scale = 1250;
    spark.life = 13;
    spark.rotSpeed = 0x1518;
    spark.yaw = (s16)(tick * 1800);
    spark.mode = 1;
    spark.accel[0] = spark.accel[1] = spark.accel[2] = flt(0);
    // Three sparks at a time. Even with the lightning branches, the sequence
    // occupies only a small fraction of the existing soft-sprite pool.
    for (int i = 0; i < 3; ++i) {
        int offset = ((tick * 17 + i * 19) % 47 - 23) * spread / 23;
        int rise = (tick * 5 + i * 13) % 36;
        spark.pos[0] = flt(center + offset);
        spark.pos[1] = flt(height + rise);
        spark.pos[2] = flt(-12 + (tick + i * 7) % 13);
        spark.velocity[0] = flt(offset) / flt(fault ? 14 : 22);
        spark.velocity[1] = flt(9 + i * 3) / flt(10);
        spark.velocity[2] = flt(7 + i) / flt(10);
        FN(void (*)(void *, int, int, void *), 0x800b09f4)(play, 1, 128, &spark);
    }
}

INLINE void cutscene(u8 *actor, u8 *play, int tick) {
    u8 *camera = AT(u8 *, play, 0x800);
    if (!HasCamera(actor)) {
        setPlayerAction(play, actor, 7);
        OldCam(actor) = AT(s16, camera, 0x142);
        OldBg(actor) = AT(s16, camera, 0x148);
        OldCamFlags(actor) = AT(u16, camera, 0x14c);
        OldFov(actor) = AT(float, camera, 0xfc);
        for (int i = 0; i < 3; ++i) {
            OldAmbient(actor, i) = AT(s16, play, 0x17090 + i * 2);
        }
        AT(u16, camera, 0x14a) &= ~1;
        FN(int (*)(void *, int), 0x800df888)(camera, 10);
        AT(s16, camera, 0x148) = -1;
        AT(u16, camera, 0x14c) |= 1 | (1 << 10);
        HasCamera(actor) = 1;
    }

    AT(float, camera, 0x50) = eased(-53, 14, tick - 20, 24) + eased(0, 100, tick - 47, 28);
    AT(float, camera, 0x54) = eased(52, 41, tick - 72, 26);
    AT(float, camera, 0x58) = eased(-42, -7, tick - 66, 27);
    AT(float, camera, 0x5c) = AT(float, camera, 0x74) = eased(9, 49, tick - 20, 67);
    AT(float, camera, 0x60) = AT(float, camera, 0x78) = eased(94, 78, tick - 56, 42);
    AT(float, camera, 0x64) = AT(float, camera, 0x7c) = eased(126, 158, tick - 21, 22) +
                                                       eased(0, -26, tick - 53, 37);
    AT(float, camera, 0xfc) = eased(52, 59, tick - 20, 21) + eased(0, -8, tick - 54, 35);

    int fault = stage(play) == WARP_LIVE;
    int pulse = 0;
    if (tick >= 35 && tick <= 52) {
        pulse = tick < 41 ? lerp(0, 72, tick - 35, 6) : lerp(72, 0, tick - 41, 11);
    } else if (tick >= 54 && tick <= 74) {
        pulse = tick < 60 ? lerp(0, 56, tick - 54, 6) : lerp(56, 0, tick - 60, 14);
    }
    AT(u8, play, 0x170e9) = pulse > 0;
    AT(u8, play, 0x170ea) = fault && tick >= 54 ? 220 : 160;
    AT(u8, play, 0x170eb) = fault && tick >= 54 ? 133 : 213;
    AT(u8, play, 0x170ec) = 255;
    AT(u8, play, 0x170ed) = pulse;
    AT(s16, play, 0x17090) = OldAmbient(actor, 0) + pulse / 5;
    AT(s16, play, 0x17092) = OldAmbient(actor, 1) + pulse / 4;
    AT(s16, play, 0x17094) = OldAmbient(actor, 2) + pulse / 2;

    if (tick >= 16 && tick <= 35 && tick % 5 == 1) {
        int side = tick & 1 ? 1 : -1;
        lightning(play, -72 + side * 23, 45 + tick % 17, -15, 35 + tick / 2, side * 0x1600, 0, 0);
        sparkles(play, -72, 35, 25, tick, 0);
    } else if (tick >= TRANSFER_TICK && tick <= RECEIVE_TICK && tick % 6 == 3) {
        int x = lerp(-65, 103, tick - TRANSFER_TICK, RECEIVE_TICK - TRANSFER_TICK);
        lightning(play, x, 72, -20, 69, -0x3a00, 1, 0);
        sparkles(play, x, 54, 38, tick, 0);
    } else if (tick == 58 || tick == 64 || tick == 72 || tick == 81) {
        lightning(play, 97, 63, -13, tick < 70 ? 66 : 38, 0x2900, 0, fault);
        lightning(play, 135, 49, -10, 48, -0x1300, 0, fault);
        sparkles(play, 118, 24, 35, tick, fault);
    }
}

INLINE void closeCutscene(u8 *actor, u8 *play) {
    if (HasCamera(actor)) {
        u8 *camera = AT(u8 *, play, 0x800);
        AT(u16, camera, 0x14a) &= ~1u;
        FN(int (*)(void *, int), 0x800df888)(camera, OldCam(actor));
        AT(s16, camera, 0x148) = OldBg(actor);
        AT(u16, camera, 0x14c) = OldCamFlags(actor);
        AT(float, camera, 0xfc) = OldFov(actor);
        AT(u8, play, 0x170e9) = 0;
        for (int i = 0; i < 3; ++i) {
            AT(s16, play, 0x17090 + i * 2) = OldAmbient(actor, i);
        }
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
    float scale = role == FLY ? flt(5) / flt(64) : role == CORPSE ? flt(7) / flt(128) : flt(1);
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
            X(actor) = eased(-95, -72, tick - FIRST_WALK_TICK, 36);
            Z(actor) = tick < ENTRY_TICK
                           ? flt(80) - flt(97) * phase(tick - FIRST_WALK_TICK, ENTRY_TICK - FIRST_WALK_TICK)
                           : flt(-17) - flt(41) * phase(tick - ENTRY_TICK, 23);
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
            setPosition(actor, 118, 0, -43);
            Z(actor) += flt(81) * phase(tick - POD_B_EXIT_TICK, 34);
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
                         state == SUCCEEDED || state == REWARDED || (state == WARP_CLEAR && tick >= POD_B_EXIT_TICK))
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
                sfx(actor, 0x4808); // Terminal confirmation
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
                stopFlyBuzz(actor);
                saveStage(play, APPROACH_CLEAR);
                Flags(actor) &= ~ATTENTION;
                return;
            }
            int loop = tick % 140;
            float x = loop < 72 ? eased(-52, 89, loop - 16, 51) : eased(89, -52, loop - 83, 55);
            float z = loop < 72 ? eased(105, 56, loop - 16, 51) : eased(56, 105, loop - 83, 55);
            int bob = tick % 32;
            float y = bob < 16 ? eased(33, 45, bob, 16) : eased(45, 33, bob - 16, 16);
            if (tick >= 142) {
                x = eased(-52, -72, tick - 142, ENTRY_TICK - 142);
                y = eased(43, 48, tick - 142, ENTRY_TICK - 142);
                z = eased(105, -28, tick - 142, ENTRY_TICK - 142);
            }
            X(actor) = x;
            Y(actor) = y;
            Z(actor) = z;
            Yaw(actor) = tick >= 142 ? -32768 : loop < 72 ? 16384 : -16384;
            focus(actor, 0);
            Flags(actor) |= ATTENTION;
            if (tick % 37 == 0) {
                sfx(actor, FLY_BUZZ);
                FlyBuzzing(actor) = 1;
            }
            FN(void (*)(void *, void *), 0x800e7bb8)(actor, actor + COLLIDER);
            FN(int (*)(void *, void *, void *), 0x800e2500)(play, play + 0x18884, actor + COLLIDER);
        } else {
            stopFlyBuzz(actor);
            Flags(actor) &= ~ATTENTION;
        }
    } else if (role == POD_A) {
        int opening = isApproaching(state) && tick >= DOOR_OPEN_TICK && tick < DOOR_OPEN_TICK + A_OPEN_DURATION;
        int closing = isSealed(state) && tick >= DOOR_CLOSE_TICK && tick < SEALED_TICK;
        doorSfx(actor, opening || closing, isSealed(state));
        if (isWarping(state) && tick >= 16 && tick < TRANSFER_TICK) {
            ChargePitch(actor) = eased(79, 112, tick - 16, TRANSFER_TICK - 16) / flt(100);
            MotorOrChargeGain(actor) = eased(28, 64, tick - 16, TRANSFER_TICK - 16) / flt(100);
            mixedSfx(actor, 0x20ed, &ChargePitch(actor), &MotorOrChargeGain(actor)); // Tower energy loop
        } else if (isWarping(state) && tick == TRANSFER_TICK) {
            transientSfx(actor, 0x28e1, 49); // Electric discharge at the sending pod
        }
    } else if (role == POD_B) {
        doorSfx(actor, isWarping(state) && tick >= POD_B_OPEN_TICK && tick < POD_B_OPEN_TICK + B_OPEN_DURATION, 0);
        if (isWarping(state) && tick == RECEIVE_TICK) {
            if (state == WARP_LIVE) {
                transientSfx(actor, 0x28e1, 61); // The receiving pod shorts out
            } else {
                transientSfx(actor, 0x28a7, 62); // Warp out at the receiving pod
            }
        }
    } else if (role == CORPSE) {
        if (state == WARP_LIVE || state == FAILED || state == FAILURE_SEEN) {
            int fall = state == WARP_LIVE ? tick - CORPSE_FALL_TICK : CORPSE_FALL_DURATION;
            float travel = phase(fall, CORPSE_FALL_DURATION);
            setPosition(actor, 118, 0, -40);
            Y(actor) = flt(25) * (flt(1) - travel * travel);
            Z(actor) += flt(81) * travel;
            focus(actor, 22);
            if (state == WARP_LIVE && fall == CORPSE_FALL_DURATION) {
                transientSfx(actor, 0x28d5, 65); // Impact as the body reaches the floor
            }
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
        } else if (state == WARP_CLEAR && tick >= POD_B_EXIT_TICK && tick < POD_B_EXIT_TICK + 34) {
            pose = 1 + (tick - POD_B_EXIT_TICK) / 3 % 6;
        }
        if (state == AVAILABLE || isApproaching(state) || (isSealed(state) && tick < ENTRY_TICK + 19) || state == SUCCEEDED ||
            state == REWARDED || (state == WARP_CLEAR && tick >= POD_B_EXIT_TICK)) {
            model = info->seth[pose];
        }
    } else if (role == POD_A) {
        int open = isApproaching(state) ? integer(eased(0, POD_OPEN_POSE, tick - DOOR_OPEN_TICK, A_OPEN_DURATION)) : 0;
        if (isSealed(state)) {
            open = integer(eased(POD_OPEN_POSE, 0, tick - DOOR_CLOSE_TICK, SEALED_TICK - DOOR_CLOSE_TICK));
        }
        model = info->pod[open];
    } else if (role == POD_B) {
        int open = isWarping(state) ? integer(eased(0, POD_OPEN_POSE, tick - POD_B_OPEN_TICK, B_OPEN_DURATION))
                                    : state >= FAILED ? POD_OPEN_POSE : 0;
        model = info->pod[open];
    } else if (role == FLY && state == APPROACH_LIVE) {
        FN(void (*)(void *, u32), 0x800bdd44)(play, info->fly[0]);
        model = info->fly[1 + (tick & 3)];
    } else if (role == CORPSE && ((state == WARP_LIVE && tick >= CORPSE_FALL_TICK) ||
                                state == FAILED || state == FAILURE_SEEN)) {
        model = info->corpse;
    }
    if (model) {
        FN(void (*)(void *, u32), 0x800bdd44)(play, model);
    }
}
