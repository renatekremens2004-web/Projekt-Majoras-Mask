typedef unsigned int u32;
typedef unsigned char u8;
typedef signed short s16;

typedef struct {
    s16 x, y, z;
    u8 attributes[10];
} Vertex;

typedef struct {
    u32 op, arg;
} Command;

static inline __attribute__((always_inline)) int wave(unsigned frame) {
    unsigned phase = frame & 63;
    int position = phase < 32 ? (int)phase - 16 : 48 - (int)phase;
    int magnitude = position < 0 ? -position : position;
    return position * (32 - magnitude);
}

static inline __attribute__((always_inline)) void pose(Vertex* vertex, int idle, int gesture, unsigned racer) {
    int x = vertex->x;
    int y = vertex->y;
    int z = vertex->z;
    if (x < -128 || x > 128 || y < -128 || y > 128 || z < -128 || z > 128)
        return;
    x *= 16; y *= 16; z *= 16;
    vertex->x = x; vertex->y = y; vertex->z = z;
    int height = y < 0 ? 0 : y;
    int reach = x < 0 ? -x : x;
    switch (racer) {
        case 0:
            vertex->x += idle * (height > 384 ? height - 384 : 0) / 2700;
            vertex->z += gesture * (height > 288 ? height - 288 : 0) / 2900;
            break;
        case 1:
            vertex->y += idle * height / 5600 - gesture * z * height / 704000;
            vertex->z += gesture * height / 4900;
            break;
        default:
            if (reach > 128 && y < 800) {
                int swing = x < 0 ? idle - gesture : idle + gesture;
                vertex->y += swing * (reach - 128) / 1850;
                vertex->z += gesture * (reach - 128) / 2750;
            }
            vertex->x += idle * height / 5200;
            break;
    }
}

u32 animate(u32 model, u8* gfx, const u8* actor, const u8* overlay) {
    const Command* original = (const Command*)(overlay + (model & 0xFFFFFF));
    unsigned racer = *(const unsigned short*)actor == 0x1e5 ? 0 :
                     *(const unsigned short*)actor == 0x1cb ? 1 : 2;
    int idle = wave((*(u32*)(gfx + 0x2c8) + 17 * racer) >> 1);
    int gesture = actor[0x3a7] ? wave(*(u32*)(gfx + 0x2c8) * (racer + 1)) : 0;
    Command** head = (Command**)(gfx + 0x2b0);
    u8** tail = (u8**)(gfx + 0x2b4);
    unsigned bytes = 0;
    unsigned count = 0;
    do {
        Command command = original[count++];
        if (command.op >> 24 == 1)
            bytes += (command.op >> 12 & 0xff) * sizeof(Vertex);
        if (command.op >> 24 == 0xdf)
            break;
    } while (count < 1000);
    if (count == 1000)
        return model;
    unsigned used = (bytes + count * sizeof(Command) + 15) & ~15;
    if (*tail - (u8*)*head < used + 20000)
        return model;

    *tail -= used;
    Command* display = (Command*)*tail;
    Vertex* vertices = (Vertex*)(*tail + bytes);
    Vertex* next = (Vertex*)display;
    display = (Command*)vertices;
    for (unsigned index = 0; index < count; index++) {
        Command command = original[index];
        unsigned offset = command.arg & 0xffffff;
        if (command.op >> 24 == 1) {
            const Vertex* source = (const Vertex*)(overlay + offset);
            command.arg = (u32)next & 0x1fffffff;
            for (unsigned left = command.op >> 12 & 0xff; left; left--) {
                *next = *source++;
                pose(next++, idle, gesture, racer);
            }
        }
        display[index] = command;
    }
    float scale;
    __asm__ volatile ("mtc1 %1, %0" : "=f" (scale) : "r" (0x3d800000));
    ((void(*)(float,float,float,int))0x8018142c)(scale,scale,scale,1);
    return (u32)display & 0x1fffffff;
}
