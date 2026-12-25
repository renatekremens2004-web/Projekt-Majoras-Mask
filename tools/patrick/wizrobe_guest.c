/* Great Bay Temple, room 5. This actor never enters a Wizrobe boss room. */
#include "gekko.h"

enum { WAIT_OWL, COMBAT, ARRIVAL, SPEECH, ATTACK, AFTERMATH, DONE = 9 };
enum { EN_WIZ = 0x15d, EN_BIGSLIME = 0x65, OWL_DIRECTOR = 0x52, TEXT_GUEST = 0x2fa6 };
enum { MOVE_ON_CEILING = 0x223c, DROP = 0x2394, WIZ_DEAD = 5, WIZ_FLAMES = 6 };
#define VTX_BYTES (162 * 16 * 2)
#define SNAPSHOT(a) ((a) + 0xa00)
_Static_assert(0xa00 + VTX_BYTES <= 0x1e40, "Guest snapshot must fit in the actor");
#define GUEST(a) AT(u8 *, a, 0x144)
#define DROP_YAW(a) AT(s16, a, 0x148)

INLINE u8 *findActor(u8 *p, int category, int id) {
    for (u8 *q = (u8 *)AT(u8 *, p, 0x1cb4 + category * 12); q; q = (u8 *)AT(u8 *, q, 0x12c))
        if (AT(u16, q, 0) == id && AT(u32, q, 0x138) && !AT(u32, q, 0x130))
            return q;
    return 0;
}
INLINE void kill(u8 *w) {
    // Removing the last ACTORCAT_ENEMY in the current room normally unlocks
    // the doors. Gekko is in ACTORCAT_BOSS, so exclude only this guest.
    AT(s8, w, 3) = -1;
    FN(void (*)(void *), 0x800b6490)(w);
}
INLINE void saveBoss(u8 *a, u8 *e, State *s, u8 *freeze) {
    s->enemy = (u32)e;
    s->oldUpdate = AT(u32, e, 0x138);
    s->oldFlags = AT(u32, e, 4);
    DROP_YAW(a) = AT(s16, e, 0x32);
    for (int j = 0; j < 103; j++)
        s->backup[j] = AT(u32, e, 0x144 + j * 4);
    for (int j = 0; j < 3; j++) {
        s->backup[104 + j] = AT(u32, e, 0x24 + j * 4);
        s->backup[107 + j] = AT(u32, e, 0x58 + j * 4);
    }
    s->backup[110] = AT(u32, e, 0x394);
    for (int j = 0; j < 162; j++)
        AT(u32, a, 0x700 + j * 4) = AT(u32, e, 0x398 + j * 4);
    u8 *v = gekkoram(e) + 0x9090;
    for (int j = 0; j < VTX_BYTES; j += 4)
        AT(u32, SNAPSHOT(a), j) = AT(u32, v, j);
    AT(u32, e, 0x138) = (u32)freeze;
    AT(u32, e, 4) |= 1u << 20;
}
INLINE void release(u8 *a, u8 *p, State *s) {
    u8 *w = (u8 *)GUEST(a);
    if (w && findActor(p, 5, EN_WIZ) == w)
        kill(w);
    GUEST(a) = 0;
    u8 *e = findActor(p, 9, EN_BIGSLIME);
    if (e && s->oldUpdate && e == (u8 *)s->enemy) {
        enemyrestore(s);
        AT(s16, e, 0x32) = DROP_YAW(a);
        AT(s16, e, 0x2bc) = ((s16 *)s->backup)[(0x2bc - 0x144) / 2];
        u8 *v = gekkoram(e) + 0x9090;
        for (int j = 0; j < VTX_BYTES; j += 4)
            AT(u32, v, j) = AT(u32, SNAPSHOT(a), j);
    }
    cameraend(s);
    FN(int (*)(void *, void *, int), 0x800b6fd0)(p, a, 6);
    s->phase = DONE;
}
void init(u8 *a, u8 *p, u8 *freeze) {
    for (int j = 0; j < sizeof(State); j += 4)
        AT(u32, S(a), j) = 0;
    GUEST(a) = 0;
}
void destroy(u8 *a, u8 *p, u8 *freeze) {
    State *s = S(a);
    if (s->phase >= ARRIVAL && s->phase < DONE)
        release(a, p, s);
}
// Native animation updates run with each actor's own segment 6. Never run
// Wizrobe's boss AI or let the death callback search a room with no platforms.
void freezeActor(u8 *a, u8 *p, u8 *freeze) {
    int ended = FN(int (*)(void *), 0x80137070)(a + 0x144);
    if (AT(u16, a, 0) == EN_BIGSLIME) {
        AT(u8, a, 0x2b2) = ended;
        return;
    }
    int act = AT(s16, a, 0x3b0);
    if ((act == WIZ_DEAD || act == WIZ_FLAMES) && AT(s16, a, 0x3c2) >= 60) {
        FN(void (*)(void *, void *), AT(u32, a, 0x3ac))(a, p);
        AT(s16, a, 0xbe) = AT(s16, a, 0x32);
        if (AT(s16, a, 0x3b2) > 0)
            AT(s16, a, 0x3b2)--;
    }
}
INLINE u32 delay(u8 *p) {
    u32 count;
    __asm__("mfc0 %0,$9" : "=r"(count));
    count ^= AT(u32, p, 0x18840) * 1013904223u;
    return 100 + ((count ^ (count >> 16)) % 68);
}
INLINE int safe(u8 *p, u8 *player, u8 *e) {
    if (!e || !gekkoram(e) || AT(u8, e, 0x2b0) || !AT(u8, e, 0xb7))
        return 0;
    u32 action = AT(u32, e, 0x188) - (u32)gekkoram(e);
    // Interrupt only normal pursuit or the windup before a drop.
    if (action != MOVE_ON_CEILING && (action != DROP || AT(s16, e, 0x2c2) < 12))
        return 0;
    if (AT(u32, player, 0x120) || AT(u8, player, 0x394) || AT(u32, player, 0x730) ||
        (AT(u32, player, 0xa6c) & 0x284028c0u) || !(AT(u16, player, 0x90) & 1))
        return 0;
    for (int j = 0; j < 12; j++)
        if (AT(u8, e, 0x689 + 0x4c * j) & 2)
            return 0;
    return 1;
}
void update(u8 *a, u8 *p, u8 *freeze) {
    State *s = S(a);
    u8 *player = (u8 *)AT(u8 *, p, 0x1ccc);
    if (!player || s->phase == DONE)
        return;
    if (s->phase == WAIT_OWL) {
        u8 *director = findActor(p, 4, OWL_DIRECTOR);
        if (!director || AT(u16, director, 0x1c) != 6 || S(director)->phase != 9 ||
            !(AT(u8, SAVE, 0xf5a) & 8))
            return;
        s->phase = COMBAT;
        s->timer = delay(p);
        return;
    }
    u8 *e = findActor(p, 9, EN_BIGSLIME);
    if (s->phase == COMBAT) {
        if (!e || AT(u8, p, 0x18875) || AT(u16, p, 0x810) || AT(u8, p, 0x1682e) || AT(u8, player, 0x394) ||
            AT(u32, player, 0x120) || !AT(u16, SAVE, 0x36))
            return;
        if (s->timer && --s->timer)
            return;
        if (!safe(p, player, e))
            return;
        // EN_WIZ_TYPE_FIRE_NO_BGM, no switch. The native actor supplies its
        // skeleton, staff, death action and per-limb effects, never room rewards.
        u8 *w = FN(void *(*)(void *, void *, int, float, float, float, int, int, int, int),
                   0x800ba9e4)(p + 0x1ca0, p, EN_WIZ, flt(1100), flt(-676), flt(-2280), 0, -0x1c00, 0, 0x27f);
        if (!w) {
            s->timer = 25;
            return;
        }
        if (AT(u32, w, 0x130) || !AT(u32, w, 0x138) ||
            !FN(int (*)(void *, void *, int), 0x800b6fd0)(p, a, 7)) {
            kill(w);
            s->timer = 25;
            return;
        }
        GUEST(a) = w;
        AT(u32, w, 0x138) = (u32)freeze;
        AT(u32, w, 4) = (AT(u32, w, 4) & ~5u) | 0x100030;
        AT(s16, w, 0x3b0) = 9;
        for (int j = 0; j < 3; j++)
            s->origin[j] = AT(float, w, 0x24 + j * 4);
        saveBoss(a, e, s, freeze);
        camerastart(a, p, s);
        animation(p, w, 0x144, 0x06002458);
        sfx(w, 0x38a4);
        s->phase = ARRIVAL;
    }
    u8 *w = (u8 *)GUEST(a);
    if (e != (u8 *)s->enemy || (w && findActor(p, 5, EN_WIZ) != w) || AT(u8, p, 0x18875)) {
        release(a, p, s);
        return;
    }
    camera(a, s);
    s->timer++;
    if (s->phase == AFTERMATH) {
        shot(s, s->shotAt[0], s->shotAt[1], s->shotAt[2], s->shotEye[0], s->shotEye[1], s->shotEye[2]);
        if (s->timer >= 16)
            release(a, p, s);
        return;
    }
    if (s->phase == ARRIVAL || s->phase == SPEECH) {
        float t = smooth(flt(s->timer) / flt(11));
        AT(float, w, 0x58) = AT(float, w, 0x5c) = AT(float, w, 0x60) = t * flt(15) / flt(1000);
        float x = s->origin[0], y = s->origin[1], z = s->origin[2];
        s->shotAt[0] = x;
        s->shotAt[1] = y + flt(75);
        s->shotAt[2] = z;
        s->shotEye[0] = x - flt(167);
        s->shotEye[1] = y + flt(118);
        s->shotEye[2] = z + flt(193);
        shot(s, x, s->shotAt[1], z, s->shotEye[0], s->shotEye[1], s->shotEye[2]);
        if (s->phase == ARRIVAL && s->timer >= 12) {
            sfx(w, 0x38a7);
            FN(void (*)(void *, int, void *), 0x80151df4)(p, TEXT_GUEST, w);
            s->phase = SPEECH;
        }
        if (s->phase == SPEECH && FN(int (*)(void *), 0x801529dc)(p + 0x4908) == 5 &&
            (AT(u16, p, 0x20) & 0x8000)) {
            FN(void (*)(void *), 0x80147cc4)(p);
            animation(p, e, 0x144, 0x0600f990);
            AT(s16, e, 0x2bc) = 0;
            s->phase = ATTACK;
            s->timer = 0;
        }
        return;
    }
    if (gekkobeat(p, w, s, s->timer, 1)) {
        u8 *c = (u8 *)s->camera;
        for (int j = 0; j < 3; j++) {
            s->shotAt[j] = AT(float, c, 0x50 + 4 * j);
            s->shotEye[j] = AT(float, c, 0x5c + 4 * j);
        }
        kill(w);
        GUEST(a) = 0;
        s->phase = AFTERMATH;
        s->timer = 0;
    }
}
