#pragma once
#define Info DoctorInfo
#include "../doctor/runtime.h"
#undef Info
typedef struct {
    u32 phase, tick, anim, frame, script, waiting, timer, buffer, collider;
    u32 camera;
    u16 setting, bg, flags, mode;
    u16 hud, padHud;
    float fov, at[3], eye[3], next[3];
    u32 sequence[4], musicChanged, savedBgm, savedEnabled;
    u16 fontMap, pad;
    float origin[3];
    u32 owl, enemy, oldUpdate, oldFlags, started;
    u32 backup[112];
    float shotAt[3], shotEye[3];
    u32 poseMode, poseFrame, poseBlend, poseReady;
    s16 poseFrom[72], poseLast[72];
    u32 crySequence[4], cryChanged;
    u16 cryFont, padCry;
    u32 frogStage, frogHits, frogAnim, frogImpact, frogTick, audioLock, oldAudioCutscene;
} State;
_Static_assert(sizeof(State) <= 0x700 - 0x1b0, "actor workspace must not overlap matrices");
#define S(a) ((State *)((a) + 0x1b0))
INLINE float clamp01(float x) {
    return x < flt(0) ? flt(0) : x > flt(1) ? flt(1) : x;
}
INLINE float smooth(float x) {
    x = clamp01(x);
    return x * x * (flt(3) - flt(2) * x);
}
INLINE float lerp(float a, float b, float t) {
    return a + (b - a) * t;
}
INLINE void turn(u8 *a, s16 target, int max) {
    s16 d = target - AT(s16, a, 0xbe);
    if (d > max)
        d = max;
    if (d < -max)
        d = -max;
    AT(s16, a, 0xbe) += d;
    AT(s16, a, 0x32) = AT(s16, a, 0xbe);
}
INLINE void shot(State *s, float ax, float ay, float az, float ex, float ey, float ez) {
    u8 *c = (u8 *)s->camera;
    AT(float, c, 0x50) = ax;
    AT(float, c, 0x54) = ay;
    AT(float, c, 0x58) = az;
    AT(float, c, 0x5c) = AT(float, c, 0x74) = ex;
    AT(float, c, 0x60) = AT(float, c, 0x78) = ey;
    AT(float, c, 0x64) = AT(float, c, 0x7c) = ez;
}
INLINE void hud(int mode) {
    if (AT(u16, SAVE, 0x3f22) != mode) {
        AT(u16, SAVE, 0x3f22) = AT(u16, SAVE, 0x3f20) = mode;
        AT(u16, SAVE, 0x3f24) = 1;
    }
}
INLINE void cameraend(State *s) {
    if (!s->camera)
        return;
    u8 *c = (u8 *)s->camera;
    FN(int (*)(void *, int), 0x800df888)(c, s->setting);
    AT(s16, c, 0x142) = s->setting;
    AT(s16, c, 0x148) = s->bg;
    AT(u16, c, 0x14c) = s->flags;
    AT(s16, c, 0x144) = s->mode;
    AT(float, c, 0xfc) = s->fov;
    for (int j = 0; j < 3; j++) {
        AT(float, c, 0x50 + 4 * j) = s->at[j];
        AT(float, c, 0x5c + 4 * j) = s->eye[j];
        AT(float, c, 0x74 + 4 * j) = s->next[j];
    }
    s->camera = 0;
    hud(s->hud);
}
INLINE void camerastart(u8 *a, u8 *p, State *s) {
    if (s->camera)
        return;
    u8 *c = AT(u8 *, p, 0x800 + 4 * AT(u16, p, 0x810));
    s->hud = AT(u16, SAVE, 0x3f22);
    s->camera = (u32)c;
    s->setting = AT(s16, c, 0x142);
    s->bg = AT(s16, c, 0x148);
    s->flags = AT(u16, c, 0x14c);
    s->mode = AT(s16, c, 0x144);
    s->fov = AT(float, c, 0xfc);
    for (int j = 0; j < 3; j++) {
        s->at[j] = AT(float, c, 0x50 + j * 4);
        s->eye[j] = AT(float, c, 0x5c + j * 4);
        s->next[j] = AT(float, c, 0x74 + j * 4);
    }
    FN(int (*)(void *, int), 0x800df888)(c, 10);
}
INLINE void camera(u8 *a, State *s) {
    if (!s->camera)
        return;
    hud(52);
    u8 *c = (u8 *)s->camera;
    int role = AT(u16, a, 0x1c);
    AT(s16, c, 0x142) = 10;
    AT(s16, c, 0x148) = -1;
    AT(u16, c, 0x14c) |= 1025;
    AT(u16, c, 0x14a) &= ~1u;
    AT(float, c, 0xfc) = flt(role == 8 ? 48 : 55);
    for (int j = 0; j < 3; j++) {
        float v = s->origin[j] + flt(j == 1 ? (role >= 5 ? 100 : 50) : 0);
        AT(float, c, 0x50 + j * 4) = v;
        float d = flt(j == 0 ? -180 : j == 1 ? (role >= 5 ? 175 : 115) : 220);
        if ((role == 1 || role == 2 || role == 5) && j == 0)
            d = flt(180);
        if (role == 2 && j == 2)
            d = flt(-220);
        AT(float, c, 0x5c + j * 4) = AT(float, c, 0x74 + j * 4) = s->origin[j] + d;
    }
}
INLINE void sfx(u8 *a, int id) {
    FN(void (*)(void *, int), 0x800b8c4c)(a, id);
}
INLINE void animation(u8 *p, u8 *a, int skel, u32 address) {
    int slot = AT(s8, a, 0x1e);
    if (slot < 0 || slot >= 35)
        return;
    u8 *obj = AT(u8 *, p, 0x17d88 + 12 + slot * 68 + 4);
    u32 old = AT(u32, (u8 *)0x801efa00, 24);
    AT(u32, (u8 *)0x801efa00, 24) = (u32)obj & 0x1fffffff;
    FN(void (*)(void *, void *), 0x801378e0)(a + skel, (void *)address);
    AT(u32, (u8 *)0x801efa00, 24) = old;
}
INLINE void animationOnce(u8 *p, u8 *a, int skel, u32 address) {
    int slot = AT(s8, a, 0x1e);
    if (slot < 0 || slot >= 35)
        return;
    u8 *obj = AT(u8 *, p, 0x17d88 + 12 + slot * 68 + 4);
    u32 old = AT(u32, (u8 *)0x801efa00, 24);
    AT(u32, (u8 *)0x801efa00, 24) = (u32)obj & 0x1fffffff;
    FN(void (*)(void *, void *), 0x801377d0)(a + skel, (void *)address);
    AT(u32, (u8 *)0x801efa00, 24) = old;
}
// Actor 0x65 has the same local PAL11 overlay layout as its original code.
// Calls stay relative to the loaded overlay, rather than assuming a RAM address.
INLINE u8 *gekkoram(u8 *e) {
    u8 *t = AT(u8 *, e, 0x140);
    return t ? AT(u8 *, t, 16) : 0;
}
INLINE float sins(s16 a) {
    return FN(float (*)(int), 0x800feb84)(a);
}
INLINE float coss(s16 a) {
    return FN(float (*)(int), 0x800feb44)(a);
}
INLINE void gekkocall(u8 *p, u8 *e, u32 offset) {
    u8 *r = gekkoram(e);
    int slot = AT(s8, e, 0x1e);
    if (!r || slot < 0 || slot >= 35)
        return;
    u8 *obj = AT(u8 *, p, 0x17d88 + 12 + slot * 68 + 4);
    u32 old = AT(u32, (u8 *)0x801efa00, 24);
    AT(u32, (u8 *)0x801efa00, 24) = (u32)obj & 0x1fffffff;
    FN(void (*)(void *), r + offset)(e);
    AT(u32, (u8 *)0x801efa00, 24) = old;
}
INLINE void gekkocopy(u8 *p, u8 *e) {
    AT(u8, e, 0x2b1) ^= 1;
    gekkocall(p, e, 0x3c8);
}
INLINE void gekkowave(u8 *p, u8 *e) {
    gekkocall(p, e, 0x105c);
    gekkocall(p, e, 0x4c4);
}
INLINE void gekkostatic(u8 *e, float blend) {
    u8 *r = gekkoram(e);
    if (!r)
        return;
    u8 *fixed = r + 0x8670;
    u8 *v = r + 0x9090 + AT(u8, e, 0x2b1) * 162 * 16;
    for (int k = 0; k < 162; k++)
        for (int j = 0; j < 3; j++) {
            int off = k * 16 + j * 2;
            AT(s16, v, off) = integer(lerp(flt(AT(s16, v, off)), flt(AT(s16, fixed, off)), blend));
        }
}
INLINE void gekkoattack(u8 *p, u8 *e, State *s) {
    s->frogAnim = s->frogHits % 3;
    s->frogImpact = 0;
    s->frogTick = 0;
    animationOnce(p, e, 0x144, s->frogAnim == 0 ? 0x0600347c : s->frogAnim == 1 ? 0x060070c4 : 0x06003f28);
    AT(float, e, 0x160) = flt(135) / flt(100);
}
INLINE void enemyrestore(State *s) {
    if (!s->enemy || !s->oldUpdate)
        return;
    u8 *e = (u8 *)s->enemy;
    for (int j = 0; j < 103; j++)
        AT(u32, e, 0x144 + j * 4) = s->backup[j];
    for (int j = 0; j < 3; j++) {
        AT(u32, e, 0x24 + j * 4) = s->backup[104 + j];
        AT(u32, e, 0x58 + j * 4) = s->backup[107 + j];
    }
    AT(u32, e, 0x394) = s->backup[110];
    for (int j = 0; j < 162; j++)
        AT(u32, e, 0x398 + j * 4) = AT(u32, (u8 *)s - 0x1b0, 0x700 + j * 4);
    u8 *r = gekkoram(e);
    if (r) {
        AT(s16, e, 0x2bc)++;
        FN(void (*)(void *), r + 0x105c)(e);
        FN(void (*)(void *), r + 0x4c4)(e);
    }
    AT(u32, e, 4) = s->oldFlags;
    AT(u32, e, 0x138) = s->oldUpdate;
    s->oldUpdate = 0;
}

// Both actors use the same grab, hit timing, recoil, slime mesh and throw.
// The skeleton and the end of the flight belong to the respective guest.
INLINE int gekkobeat(u8 *p, u8 *o, State *s, u32 t, int wizard) {
    u8 *e = (u8 *)s->enemy;
    gekkocopy(p, e);
    u32 q = ++s->frogTick;
    const float cx = flt(1200), cy = flt(-540), cz = flt(-2380);
    float shake = flt(0);
    // The slime comes to the guest. It closes around his feet before he is yanked
    // off the floor; there is no unsupported flight across the room.
    if (s->frogStage == 0) {
        float v = smooth(flt(q) / flt(24));
        float ex = *(float *)&s->backup[104], ey = *(float *)&s->backup[105], ez = *(float *)&s->backup[106];
        AT(float, e, 0x24) = lerp(ex, cx, v);
        AT(float, e, 0x28) = lerp(ey, cy + flt(20), v);
        AT(float, e, 0x2c) = lerp(ez, cz, v);
        AT(float, e, 0x58) = AT(float, e, 0x60) = lerp(flt(15) / flt(100), flt(21) / flt(100), v);
        AT(float, e, 0x5c) = lerp(flt(75) / flt(1000), flt(14) / flt(100), v);
        gekkostatic(e, flt(1) / flt(25 - q));
        gekkocall(p, e, 0x4c4);
        if (q == 14) {
            sfx(e, 0x38d4);
            if (wizard) {
                animationOnce(p, o, 0x144, 0x06002218);
                sfx(o, 0x38a9);
            } else {
                AT(void *, o, 0x3d4) = o + 0x190;
                animation(p, o, 0x190, 0x06001adc);
                AT(float, o, 0x1ac) = flt(16) / flt(10);
            }
        }
        if (q >= 24) {
            s->frogStage = 1;
            s->frogTick = 0;
        }
    } else if (s->frogStage == 1) {
        float v = flt(q) / flt(15);
        AT(float, e, 0x24) = cx;
        AT(float, e, 0x28) = lerp(cy + flt(20), cy, v);
        AT(float, e, 0x2c) = cz;
        AT(float, e, 0x58) = AT(float, e, 0x60) = lerp(flt(21) / flt(100), flt(15) / flt(100), v);
        AT(float, e, 0x5c) = lerp(flt(14) / flt(100), flt(75) / flt(1000), v);
        AT(float, o, 0x24) = lerp(s->origin[0], cx, v * v);
        AT(float, o, 0x28) = lerp(s->origin[1], cy - flt(65), v * v);
        AT(float, o, 0x2c) = lerp(s->origin[2], cz, v * v);
        AT(s16, o, 0xbc) = integer(flt(-1700) * v);
        AT(s16, e, 0x2ce) = 0;
        AT(s16, e, 0x2d0) = 0x2000;
        AT(s16, e, 0x2d2) = 0;
        AT(float, e, 0x2d4) = -sins(0x2000) * flt(50) * v;
        AT(float, e, 0x2d8) = flt(-40) * v;
        AT(float, e, 0x2dc) = -coss(0x2000) * flt(50) * v;
        gekkowave(p, e);
        if (q >= 15) {
            s->frogStage = 2;
            s->frogTick = 0;
            if (!wizard) {
                AT(void *, o, 0x3d4) = o + 0x2d0;
                animation(p, o, 0x2d0, 0x0600cdb0);
            }
            gekkoattack(p, e, s);
        }
    } else if (s->frogStage == 2) {
        s16 target = 0x2000 + (s->frogHits / 2) * 0x2aaa, d = target - AT(s16, e, 0x2d0);
        if (d > 2400)
            d = 2400;
        if (d < -2400)
            d = -2400;
        AT(s16, e, 0x2d0) += d;
        s16 yaw = AT(s16, e, 0x2d0);
        AT(float, e, 0x2d4) = -sins(yaw) * flt(50);
        AT(float, e, 0x2d8) = flt(-40);
        AT(float, e, 0x2dc) = -coss(yaw) * flt(50);
        AT(s16, e, 0x2ce) = AT(s16, e, 0x2d2) = 0;
        float f = AT(float, e, 0x15c), impact = flt(s->frogAnim == 1 ? 9 : 2);
        if (!s->frogImpact && f >= impact) {
            s->frogImpact = 1;
            s->frame = 9;
            AT(u16, o, 0x11a) = 0x9f04;
            AT(u8, o, 0x11c) = 4;
            sfx(e, s->frogAnim == 2 ? 0x3966 : 0x3961);
            if (wizard) {
                animationOnce(p, o, 0x144, 0x06002218);
                sfx(o, 0x38a9);
            } else
                sfx(o, 0x3926);
        }
        float recoil = s->frame ? flt(s->frame--) / flt(9) : flt(0);
        shake = recoil * flt(s->frogHits % 2 ? 4 : -4);
        AT(float, e, 0x58) = flt(15) / flt(100) + sins(s->frame * 0x3333) * recoil * flt(12) / flt(1000);
        AT(float, e, 0x60) = flt(3) / flt(10) - AT(float, e, 0x58);
        AT(float, e, 0x5c) = flt(75) / flt(1000) + coss(s->frame * 0x3333) * recoil * flt(7) / flt(1000);
        AT(float, o, 0x24) = cx + sins(yaw) * flt(23) * recoil;
        AT(float, o, 0x28) = cy - flt(65) - recoil * flt(4);
        AT(float, o, 0x2c) = cz + coss(yaw) * flt(23) * recoil;
        AT(s16, o, 0xbc) = integer(recoil * flt(-2500));
        AT(s16, o, 0xc0) = integer(recoil * flt(s->frogHits % 2 ? 1100 : -1100));
        turn(o, yaw + 0x8000, 1600);
        gekkowave(p, e);
        if (q % 8 == 0)
            sfx(e, 0x3939);
        if (f >= AT(float, e, 0x154)) {
            if (++s->frogHits < 14)
                gekkoattack(p, e, s);
            else {
                s->frogStage = 3;
                s->frogTick = 0;
                AT(s16, e, 0x32) = 0x3000;
                gekkocall(p, e, 0x40e4);
                AT(float, e, 0x160) = flt(1);
                sfx(e, 0x3962);
            }
        }
    } else if (s->frogStage == 3) {
        // Original throw preparation deforms the same native slime vertices. The
        // final five frames stretch the body in the exact launch direction.
        float u = clamp01(flt(q) / flt(27));
        s16 yaw = 0x3000;
        AT(s16, e, 0x2d0) = yaw;
        AT(float, e, 0x2d4) = -sins(yaw) * flt(50) * (flt(1) - u);
        AT(float, e, 0x2d8) = flt(-40);
        AT(float, e, 0x2dc) = -coss(yaw) * flt(50) * (flt(1) - u);
        AT(float, o, 0x24) = cx;
        AT(float, o, 0x28) = cy - flt(65);
        AT(float, o, 0x2c) = cz;
        AT(s16, o, 0xbc) = AT(s16, o, 0xc0) = 0;
        u8 *r = gekkoram(e), *fixed = r + 0x8670, *v = r + 0x9090 + AT(u8, e, 0x2b1) * 162 * 16;
        float scale;
        if (q <= 27)
            scale = flt(1) - coss(integer(flt(q) * flt(32768) / flt(27)));
        else {
            float burst = (flt(1) - coss(integer(flt(q - 27) * flt(32768) / flt(5)))) / flt(2);
            scale = flt(2) - flt(3) * burst;
            AT(float, o, 0x24) = cx + sins(yaw) * flt(160) * burst;
            AT(float, o, 0x28) = cy - flt(65) + flt(80) * burst;
            AT(float, o, 0x2c) = cz + coss(yaw) * flt(160) * burst;
            if (q == 28) {
                sfx(e, 0x38d8);
                sfx(e, 0x3961);
            }
        }
        for (int k = 0; k < 162; k++)
            for (int j = 0; j < 3; j++) {
                int off = k * 16 + j * 2;
                float orig = flt(AT(s16, fixed, off));
                AT(s16, v, off) = integer(orig * (flt(1) - scale * AT(float, e, 0x398 + k * 4)));
            }
        gekkocall(p, e, 0x4c4);
        if (q >= 32) {
            s->frogStage = 4;
            s->frogTick = 0;
            if (wizard) {
                // EnWiz_SetupDead, with OBJECT_WIZ mapped to segment 6.
                AT(s16, o, 0x32) = AT(s16, o, 0xbe);
                gekkocall(p, o, 0x231c);
                sfx(o, 0x38aa);
            } else {
                sfx(o, 0x3926);
                AT(void *, o, 0x3d4) = o + 0x190;
                animation(p, o, 0x190, 0x06001adc);
                AT(float, o, 0x1ac) = flt(2);
            }
        }
    } else {
        // Fast horizontal ejection, tumbling flight, hard floor contact, then a
        // short skid. The owl remains in frame for the whole impact.
        float f = flt(q), flight = f > flt(22) ? flt(22) : f;
        s16 yaw = 0x3000;
        float travel = flt(160) + flight * flt(12);
        AT(float, o, 0x24) = cx + sins(yaw) * travel;
        AT(float, o, 0x2c) = cz + coss(yaw) * travel;
        float y = cy + flt(15) + flight * flt(7) - flight * flight * flt(66) / flt(100);
        AT(float, o, 0x28) = y < flt(-665) ? flt(-665) : y;
        if (wizard) {
            if (q == 22)
                sfx(o, 0x2896);
            // One native spin, followed by the limb flames. Stop before the
            // final platform search, which requires at least two pedestals.
            if (AT(s16, o, 0x3c2) < 60 || q >= 100) {
                FN(void (*)(void *, void *, int, int), 0x800f0308)(p, o + 0x24, 50, 0x3878);
                return 1;
            }
        } else {
            AT(s16, o, 0xbc) =
                q < 22 ? q * 2450 : integer(flt(22 * 2450) + flt(1400) * smooth(flt(q - 22) / flt(8)));
            AT(s16, o, 0xc0) = q < 22 ? q * 550 : 12100;
            if (q == 22) {
                sfx(o, 0x2896);
                sfx(o, 0x3926);
                AT(float, o, 0x1ac) = flt(0);
            }
            if (q > 22) {
                float skid = flt(25) * smooth(flt(q - 22) / flt(10));
                AT(float, o, 0x24) += sins(yaw) * skid;
                AT(float, o, 0x2c) += coss(yaw) * skid;
            }
        }
        gekkostatic(e, flt(1) / flt(8));
        gekkocall(p, e, 0x4c4);
        if (!wizard && q >= 42) {
            struct {
                float pos[3], velocity[3], accel[3];
                s16 scale, step;
                u32 prim, env;
                int life;
            } fx;
            for (int j = 0; j < 3; j++) {
                fx.pos[j] = AT(float, o, 0x24 + j * 4);
                fx.velocity[j] = flt(j == 1 ? 1 : 0);
                fx.accel[j] = flt(0);
            }
            fx.scale = 150;
            fx.step = 15;
            fx.prim = 0xd0d0e0ff;
            fx.env = 0x483058ff;
            fx.life = 16;
            FN(void (*)(void *, int, int, void *), 0x800b09f4)(p, 0x20, 128, &fx);
            return 1;
        }
    }
    float wide = smooth(flt(t) / flt(12));
    // Keep the taller guest and his staff in frame and stay clear of the wall grating.
    float eyeX = flt(wizard ? 1090 : 975), eyeY = flt(wizard ? -476 : -420);
    float eyeZ = flt(wizard ? -2690 : -2650), focus = cy + flt(wizard ? 10 : -10);
    shot(s, lerp(s->shotAt[0], cx, wide), lerp(s->shotAt[1], focus, wide) + shake,
         lerp(s->shotAt[2], cz, wide), lerp(s->shotEye[0], eyeX, wide),
         lerp(s->shotEye[1], eyeY, wide) + shake, lerp(s->shotEye[2], eyeZ, wide));
    if (s->frogStage == 4) {
        float u = smooth(flt(s->frogTick) / flt(10));
        float x = AT(float, o, 0x24), y = AT(float, o, 0x28), z = AT(float, o, 0x2c);
        shot(s, lerp(cx, x, u), lerp(focus, y + flt(wizard ? 75 : 35), u), lerp(cz, z, u),
             lerp(eyeX, x - flt(wizard ? 166 : 240), u), lerp(eyeY, y + flt(wizard ? 120 : 180), u),
             lerp(eyeZ, z - flt(wizard ? 218 : 290), u));
        AT(float, ((u8 *)s->camera), 0xfc) = flt(60);
    }
    return 0;
}
