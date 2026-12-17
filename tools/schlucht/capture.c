/* PAL Rev 1. Capture GLideN64 at its original 4:3 aspect. The fixture
 * optionally selects an entrance before boot. Once the scene loads, all
 * camera changes and movement are made by controller input alone.
 * Use a private, empty output directory for each run.
 */
#include <signal.h>
#include <execinfo.h>
#include <unistd.h>
#include "libretro.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
#include <math.h>
static uint8_t *ram;
static unsigned frame, buttons, fmt;
static int stick_x, stick_y, right_x, right_y;
static FILE *video, *audio;
static int capture, read_frame, received;
static size_t video_frames, audio_frames;
static const struct retro_core_option_v2_definition *defaults;
static unsigned char pixels[960 * 720 * 3];
#include "native_hardware_720.h"
static uint32_t r32(unsigned a) {
    uint32_t x;
    memcpy(&x, ram + (a & 0x7fffff), 4);
    return x;
}
static unsigned r8(unsigned a) { return ram[(a & 0x7fffff) ^ 3]; }
static unsigned r16(unsigned a) { return r8(a) * 256 + r8(a + 1); }
static float rf(unsigned a) {
    uint32_t x = r32(a);
    float y;
    memcpy(&y, &x, 4);
    return y;
}
static void w32(unsigned a, unsigned x) { memcpy(ram + (a & 0x7fffff), &x, 4); }
static void w8(unsigned a, unsigned x) { ram[(a & 0x7fffff) ^ 3] = x; }
static void w16(unsigned a, unsigned x) {
    w8(a, x >> 8);
    w8(a + 1, x);
}
static void logmsg(enum retro_log_level l, const char *fmt, ...) {
    if (l == RETRO_LOG_DEBUG)
        return;
    va_list v;
    va_start(v, fmt);
    vfprintf(stderr, fmt, v);
    va_end(v);
}
static bool env(unsigned cmd, void *data) {
    static const char *path = ".";
    switch (cmd) {
    case RETRO_ENVIRONMENT_GET_CORE_OPTIONS_VERSION:
        *(unsigned *)data = 2;
        return true;
    case RETRO_ENVIRONMENT_SET_CORE_OPTIONS_V2:
        defaults = ((struct retro_core_options_v2 *)data)->definitions;
        return true;
    case RETRO_ENVIRONMENT_SET_CORE_OPTIONS_V2_INTL:
        defaults = ((struct retro_core_options_v2_intl *)data)->us->definitions;
        return true;
    case RETRO_ENVIRONMENT_SET_HW_RENDER: {
        struct retro_hw_render_callback *h = data;
        h->get_current_framebuffer = framebuffer;
        h->get_proc_address = glproc;
        hardware = *h;
        fprintf(stderr, "Hardware request context %u version %u.%u bottom=%d\n", h->context_type,
                h->version_major, h->version_minor, h->bottom_left_origin);
        return true;
    }
    case RETRO_ENVIRONMENT_GET_PREFERRED_HW_RENDER:
        *(unsigned *)data = RETRO_HW_CONTEXT_OPENGL_CORE;
        return true;
    case RETRO_ENVIRONMENT_GET_LOG_INTERFACE:
        ((struct retro_log_callback *)data)->log = logmsg;
        return true;
    case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
    case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:
        *(const char **)data = path;
        return true;
    case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:
        fmt = *(enum retro_pixel_format *)data;
        return true;
    case RETRO_ENVIRONMENT_GET_INPUT_BITMASKS:
        return true;
    case RETRO_ENVIRONMENT_GET_CAN_DUPE:
        *(bool *)data = true;
        return true;
    case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:
        *(bool *)data = false;
        return true;
    case RETRO_ENVIRONMENT_GET_VARIABLE: {
        struct retro_variable *v = data;
        v->value = NULL;
        if (defaults)
            for (const struct retro_core_option_v2_definition *d = defaults; d->key; d++)
                if (!strcmp(d->key, v->key)) {
                    v->value = d->default_value;
                    break;
                }
        if (strstr(v->key, "-rdp-plugin"))
            v->value = "gliden64";
        if (strstr(v->key, "-astick-sensitivity"))
            v->value = "100";
        if (strstr(v->key, "-astick-deadzone"))
            v->value = "15";
        if (strstr(v->key, "-rsp-plugin"))
            v->value = "hle";
        if (strstr(v->key, "-cpucore"))
            v->value = "dynamic_recompiler";
        if (strstr(v->key, "-angrylion-multithread"))
            v->value = "1";
        if (strstr(v->key, "-43screensize"))
            v->value = getenv("ROUTE_ONLY") ? "320x240" : "960x720";
        if (strstr(v->key, "-EnableNativeResFactor"))
            v->value = "0";
        if (strstr(v->key, "-ThreadedRenderer"))
            v->value = "False";
        if (strstr(v->key, "-aspect"))
            v->value = "4:3";
        if (strstr(v->key, "-BilinearMode"))
            v->value = "standard";
        if (strstr(v->key, "-FrameDuping"))
            v->value = "True";
        return v->value != NULL;
    }
    default:
        return false;
    }
}
static void vid(const void *src, unsigned w, unsigned h, size_t pitch) {
    (void)pitch;
    if (!src || !w || !h || !read_frame)
        return;
    if (src == RETRO_HW_FRAME_BUFFER_VALID) {
        glBindFramebuffer(0x8d40, 0);
        glPixelStorei(0x0d05, 1);
        glFinish();
        glReadPixels(0, 0, 960, 720, 0x1908, 0x1401, rgba);
        for (unsigned y = 0; y < 720; y++)
            for (unsigned x = 0; x < 960; x++) {
                unsigned a = ((719 - y) * 960 + x) * 4, b = (y * 960 + x) * 3;
                pixels[b] = rgba[a];
                pixels[b + 1] = rgba[a + 1];
                pixels[b + 2] = rgba[a + 2];
            }
        received = 1;
    }
}
static size_t sound(const int16_t *d, size_t n) {
    if (capture && audio)
        audio_frames += fwrite(d, 4, n, audio);
    return n;
}
static void samp(int16_t l, int16_t r) {
    int16_t d[] = {l, r};
    sound(d, 1);
}
static void poll(void) {}
static int16_t input(unsigned p, unsigned dev, unsigned idx, unsigned id) {
    if (p)
        return 0;
    if (dev == RETRO_DEVICE_ANALOG && idx == RETRO_DEVICE_INDEX_ANALOG_RIGHT)
        return id == 0 ? right_x : right_y;
    if (dev == RETRO_DEVICE_ANALOG && idx == RETRO_DEVICE_INDEX_ANALOG_LEFT)
        return id == 1 ? stick_y : stick_x;
    if (dev != RETRO_DEVICE_JOYPAD)
        return 0;
    return id == RETRO_DEVICE_ID_JOYPAD_MASK ? buttons : id < 16 && ((buttons >> id) & 1);
}
static unsigned play(void) {
    static unsigned p = 0x3de360;
    if (p && r32(p + 0x800) == (0x80000000u | (p + 0x220)))
        return p;
    if (frame % 15)
        return 0;
    for (p = 0x200000; p < 0x780000; p += 8)
        if (r32(p + 0x800) == (0x80000000u | (p + 0x220)) && r16(p + 0xa4) < 0x72)
            return p;
    return p = 0;
}
static int n64_pointer(unsigned a) { return a >= 0x80000000u && a < 0x80800000u; }
static unsigned grounded_vis, wall_vis;
static unsigned min_free = 0xffffffffu, min_largest = 0xffffffffu, max_room, failed_frames, samples,
                max_nodes, node_capacity, water_frames;
static void sample_memory(unsigned p) {
    unsigned cm = r16(p + 0x830 + 0x44), cn = r16(p + 0x830 + 0x46);
    node_capacity = cm;
    if (cn > max_nodes)
        max_nodes = cn;
    unsigned pl = r32(p + 0x1ccc);
    if (n64_pointer(pl)) {
        if (rf(pl + 0x8c) > 0)
            water_frames++;
        if (r16(pl + 0x90) & 1)
            grounded_vis++;
        if (r16(pl + 0x90) & 8)
            wall_vis++;
    }
    if (cn >= cm) {
        fprintf(stderr, "COLLISION NODE OVERFLOW %u/%u\n", cn, cm);
        exit(99);
    }
    unsigned a = 0x1ec980, node = r32(a), previous = 0, count = 0, free_bytes = 0, largest = 0;
    if (r8(a + 0x21) != 1)
        return;
    while (n64_pointer(node) && r16(node) == 0x7373 && count < 1000 && r32(node + 12) == previous) {
        unsigned bytes = r32(node + 4);
        if (r16(node + 2)) {
            free_bytes += bytes;
            if (bytes > largest)
                largest = bytes;
        }
        previous = node;
        node = r32(node + 8);
        count++;
    }
    if (node != 0 || count < 2)
        return;
    samples++;
    if (r8(a + 0x20))
        failed_frames++;
    if (free_bytes < min_free)
        min_free = free_bytes;
    if (largest < min_largest)
        min_largest = largest;
    unsigned start = r32(p + 0x18708), end = r32(p + 0x1870c);
    if (n64_pointer(start) && n64_pointer(end) && end > start && end - start > max_room)
        max_room = end - start;
}
static void crash(int sig) {
    void *calls[32];
    int n = backtrace(calls, 32);
    backtrace_symbols_fd(calls, n, 2);
    _exit(128 + sig);
}
static unsigned qa_u32(FILE *f) {
    unsigned char b[4];
    if (fread(b, 1, 4, f) != 4)
        exit(65);
    return (unsigned)b[0] | (unsigned)b[1] << 8 | (unsigned)b[2] << 16 | (unsigned)b[3] << 24;
}
static void qa_apply(void *data, size_t n, const char *path) {
    FILE *f = fopen(path, "rb");
    char magic[4];
    if (!f || fread(magic, 1, 4, f) != 4 || memcmp(magic, "MMQA", 4))
        exit(66);
    unsigned count = qa_u32(f);
    if (count > 100000)
        exit(67);
    for (unsigned i = 0; i < count; i++) {
        unsigned off = qa_u32(f), bytes = qa_u32(f);
        if ((unsigned long long)off + bytes > n || fread((unsigned char *)data + off, 1, bytes, f) != bytes)
            exit(68);
    }
    if (fgetc(f) != EOF)
        exit(69);
    fclose(f);
    fprintf(stderr, "PRIVATE MEMORY START: %u bounded regions; source ROM untouched\n", count);
}

struct Pad {
    unsigned start, end;
    int x, y, mask, rx, ry;
};
// Exclusive end times, in PAL video interrupts (50 Hz). C-up enters
// first person, left stick controls pitch and yaw, then C-up exits.
static struct Pad pad[1024] = {
    {120, 279, 0, -28000, 0, 0, 0},   {315, 324, 0, 0, 0, 0, -32767},    {363, 402, 0, 17200, 0, 0, 0},
    {402, 471, 0, 22300, 0, 0, 0},    {471, 537, -9100, 23600, 0, 0, 0}, {537, 579, 0, 26000, 0, 0, 0},
    {579, 711, 9100, 23600, 0, 0, 0}, {711, 756, 0, 25200, 0, 0, 0},     {756, 822, -9100, 23600, 0, 0, 0},
    {822, 888, 0, 17200, 0, 0, 0},    {888, 942, 0, 10600, 0, 0, 0},     {966, 975, 0, 0, 0, 0, -32767},
    {1035, 1410, 0, -30000, 0, 0, 0}};
static unsigned count = 13;

static void load_pad(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) {
        perror(path);
        exit(64);
    }
    count = 0;
    char line[512];
    while (fgets(line, sizeof line, f)) {
        char *p = line;
        while (*p == ' ' || *p == '\t')
            p++;
        if (*p == '#' || *p == '\r' || *p == '\n' || !*p)
            continue;
        struct Pad a = {0};
        int n = sscanf(p, "%u%u%d%d%i%d%d", &a.start, &a.end, &a.x, &a.y, &a.mask, &a.rx, &a.ry);
        if (n < 4 || a.start >= a.end || count >= sizeof pad / sizeof *pad || a.x < -32767 || a.x > 32767 ||
            a.y < -32767 || a.y > 32767 || a.rx < -32767 || a.rx > 32767 || a.ry < -32767 || a.ry > 32767 ||
            a.mask < 0 || a.mask > 65535) {
            fprintf(stderr, "Invalid controller row %s", line);
            exit(64);
        }
        pad[count++] = a;
    }
    fclose(f);
}

static void set_pad(unsigned t) {
    buttons = 0;
    stick_x = stick_y = right_x = right_y = 0;
    for (unsigned i = 0; i < count; i++) {
        struct Pad a = pad[i];
        if (a.start <= t && t < a.end) {
            stick_x = a.x;
            stick_y = a.y;
            buttons = a.mask;
            right_x = a.rx;
            right_y = a.ry;
        }
    }
}

static void shot(unsigned t) {
    char name[64];
    snprintf(name, sizeof name, "shot-%05u.ppm", t);
    FILE *f = fopen(name, "wb");
    if (!f)
        exit(8);
    fprintf(f, "P6\n960 720\n255\n");
    if (fwrite(pixels, 1, sizeof pixels, f) != sizeof pixels || fclose(f))
        exit(9);
}

static void boot(unsigned p, unsigned entrance) {
    // Initialize a private human Link save, day one, noon, Kokiri sword.
    unsigned save = 0x1e6ef0;
    w32(save + 0x1c, 1);
    w8(save + 0x22, 1);
    w16(save + 0x2a, 1);
    w8(save + 0x70, 0);
    w8(save + 0x20, 4);
    w8(save + 0x21, 0);
    w8(save + 5, 0);
    w8(save + 0x71, 1);
    w32(save + 0xb8, r32(save + 0xb8) | 3);
    w8(save + 0xa1, 50);
    w8(save + 0x4d, 1);
    w8(save + 0x5d, 1);
    w8(save + 0x99, 0x34);
    w32(save + 0x3ca0, 0);
    w32(save + 0x3ca4, 0);
    w32(save + 0x3ca8, 0);
    w32(save + 0x3cac, 0);
    w32(save + 0x3cb0, 0);
    w8(save + 0x3f42, 2);
    w16(save + 0x3f4a, 0);
    w16(save + 0x3f4e, 0xffff);
    w32(save + 0x14, 0);
    w32(save + 0x10, 0);
    w8(save + 0x3f4c, 0);
    w32(save + 8, 0);
    w16(save + 0xc, 0x8000);
    w32(save + 0x18, 1);
    w8(save + 0x38, 1);
    w8(save + 0x42, 1);
    w8(save + 0xd3, 20);
    w16(save + 0x34, 0x50);
    w16(save + 0x36, 0x50);
    w16(save + 0x6c, 0x11);
    w16(save + 0x3a, 0);
    if (getenv("ROUTE_ONLY") || entrance==0x1a00) {
        // The test save has previously seen the Clock Tower opening cutscene
        // and shown the Kokiri sword to the south guard. Never set in-game.
        w8(save + 0xef8 + 59, r8(save + 0xef8 + 59) | 4);
        w8(save + 0xef8 + 12, r8(save + 0xef8 + 12) | 0x20);
        w8(save + 0xef8, r8(save + 0xef8) | 2);
    }
    w16(p + 0x1887a, entrance);
    w8(p + 0x1887f, 2);
    w8(p + 0x18875, 20);
}

static void report(FILE *csv, unsigned t, unsigned p, unsigned pl) {
    unsigned ci = r16(p + 0x810);
    if (ci >= 4)
        return;
    unsigned c = r32(p + 0x800 + 4 * ci);
    if (!n64_pointer(c))
        return;
    float x = rf(pl + 0x24), y = rf(pl + 0x28), z = rf(pl + 0x2c);
    float ex = rf(c + 0x5c), ey = rf(c + 0x60), ez = rf(c + 0x64);
    float dx = rf(c + 0x50) - ex, dy = rf(c + 0x54) - ey, dz = rf(c + 0x58) - ez;
    float yaw = atan2f(dx, -dz) * 180 / M_PI, pitch = atan2f(dy, hypotf(dx, dz)) * 180 / M_PI;
    unsigned mode = r16(c + 0x144), room = r8(p + 0x186e0), bg = r16(pl + 0x90);
    if (t % 30 == 0)
        fprintf(stderr, "VI %u f=%u room=%u pos=%.1f,%.1f,%.1f bg=%x cam=%u yaw=%.1f pitch=%.1f BGM=%u/%u\n",
                t, frame, room, x, y, z, bg, mode, yaw, pitch, r8(0x801fc910), r8(0x801fc914));
    fprintf(csv, "%u,%u,%zu,%u,%.2f,%.2f,%.2f,%u,%u,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%u,%d,%d,%d,%d\n", t, frame,
            audio_frames, room, x, y, z, bg, mode, ex, ey, ez, yaw, pitch, rf(c + 0xfc), buttons, stick_x,
            stick_y, right_x, right_y);
}

int main(int argc, char **argv) {
    signal(SIGSEGV, crash);
    if (argc < 6 || argc > 9) {
        fprintf(stderr,
                "Usage: %s ROM ENTRANCE SCENE VIs RECORD [MMQA|-] [PAD|-] [SHOT_INTERVAL]\n"
                "VIs from scene load, PAL 50 Hz. RECORD 1 writes video.mp4 and audio.raw.\n"
                "PAD rows: startVI endVI stickX stickY [buttons [rightX rightY]], end exclusive.\n"
                "Pass - for default route. Buttons are libretro bit masks. C-Up is rightY=-32767.\n",
                argv[0]);
        return 64;
    }
    unsigned entrance = strtoul(argv[2], 0, 0), scene = strtoul(argv[3], 0, 0);
    unsigned total = strtoul(argv[4], 0, 0), record = strtoul(argv[5], 0, 0);
    unsigned interval = argc == 9 ? strtoul(argv[8], 0, 0) : 60;
    if (getenv("ROUTE_ONLY") && (record || interval))
        return 64;
    const char *to = getenv("EXPECT_EXIT");
    unsigned next = to ? strtoul(to, NULL, 0) : 0;
    unsigned arrived = 0;
    int roundtrip = getenv("GATE_LOOP") != NULL;
    if (roundtrip && (!to || scene != 0x6f || next != 6 || record || interval))
        return 64;
    if (to && (next >= 0x72 || next == scene))
        return 64;
    if (entrance > 0xffff || scene >= 0x72 || !total || total > 360000 || record > 1)
        return 64;
    if (argc >= 8 && strcmp(argv[7], "-"))
        load_pad(argv[7]);
    retro_set_environment(env);
    retro_set_video_refresh(vid);
    retro_set_audio_sample(samp);
    retro_set_audio_sample_batch(sound);
    retro_set_input_poll(poll);
    retro_set_input_state(input);
    retro_init();
    start_graphics();
    FILE *file = fopen(argv[1], "rb");
    if (!file)
        return 2;
    fseek(file, 0, SEEK_END);
    size_t n = ftell(file);
    rewind(file);
    void *data = malloc(n);
    if (fread(data, 1, n, file) != n)
        return 3;
    fclose(file);
    if (argc >= 7 && strcmp(argv[6], "-"))
        qa_apply(data, n, argv[6]);
    struct retro_game_info game = {.path = argv[1], .data = data, .size = n};
    if (!retro_load_game(&game))
        return 4;
    if (hardware.context_reset)
        hardware.context_reset();
    retro_set_controller_port_device(0, RETRO_DEVICE_JOYPAD);
    retro_run();
    ram = retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
    fprintf(stderr, "SYSTEM RAM %zu\n", retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM));
    if (!ram || retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM) != 8388608)
        return 5;

    unsigned requested = 0, start = 0, missed = 0;
    FILE *csv = fopen("route.csv", "w");
    if (!csv)
        return 8;
    fprintf(csv, "vi,frame,audio,room,x,y,z,bg,mode,eyeX,eyeY,eyeZ,yaw,pitch,fov,buttons,xInput,yInput,"
                 "rightX,rightY\n");
    for (frame = 0; frame < total + 1800; frame++) {
        unsigned p = frame > 120 ? play() : 0;
        unsigned sc = p ? r16(p + 0xa4) : 0xffff;
        unsigned pl = p ? r32(p + 0x1ccc) : 0;
        if (!requested && p && frame > 330) {
            boot(p, entrance);
            requested = frame;
        }
        int ready = requested && frame > requested + 90 && p && sc == scene && n64_pointer(pl) &&
                    r8(p + 0x18875) == 0;
        if (!start && !ready) {
            if (frame % 100 == 0)
                fprintf(stderr, "BOOT f=%u scene=%x trans=%u\n", frame, sc, p ? r8(p + 0x18875) : 255);
            if (frame >= 1800)
                return 13;
            retro_run();
            continue;
        }
        if (!start) {
            start = frame;
            fprintf(stderr, "START f=%u scene=%x\n", frame, sc);
            if (record) {
                video = popen("ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 "
                              "-framerate 50/3 -i pipe:0 -an -c:v libx264 -preset veryfast -crf 12 -threads "
                              "2 -pix_fmt yuv420p video.mp4",
                              "w");
                audio = fopen("audio.raw", "wb");
                if (!video || !audio)
                    return 8;
                capture = 1;
            }
        }
        unsigned t = frame - start;
        if (t == total)
            break;
        if (ready) {
            set_pad(t);
            sample_memory(p);
        } else if (to) {
            buttons = stick_x = stick_y = right_x = right_y = 0;
            if (p && sc == next && n64_pointer(pl) && !r8(p + 0x18875)) {
                if (++arrived == 60) {
                    fprintf(stderr, "EXIT to=%x vi=%u pos=%.2f,%.2f,%.2f health=%d\n", sc, t,
                            rf(pl + 0x24), rf(pl + 0x28), rf(pl + 0x2c), r16(0x801e6ef0 + 0x36));
                    if (roundtrip && next == 6) {
                        scene = 6;
                        next = 0x6f;
                        arrived = 0;
                    } else if (!record && !interval) break;
                }
            } else {
                arrived = 0;
            }
        } else {
            fprintf(stderr, "Unexpected transition at VI %u, scene=%x\n", t, sc);
            break;
        }
        if (t % 3 == 0) {
            if (p && n64_pointer(pl)) report(csv, t, p, pl);
            if (p && sc==6 && n64_pointer(pl)) {
                unsigned obj=r32(p+0x1cc0);
                if (t%30==0 || !r16(0x801e6ef0+0x36))
                    fprintf(stderr,"STATUS t=%u hp=%u cs=%u stage=%d tick=%d gameover=%u\n",
                            t,r16(0x801e6ef0+0x36),r8(pl+0x394),
                            n64_pointer(obj)?r32(obj+0x1098):-1,n64_pointer(obj)?r32(obj+0x109c):-1,r8(p+0x17000));
            }
        }
        int still = interval && t % interval == 0;
        read_frame = still || (record && t % 3 == 0);
        received = 0;
        retro_run();
        if (read_frame && !received)
            missed++;
        if (still)
            shot(t);
        if (record && t % 3 == 0) {
            if (fwrite(pixels, 1, sizeof pixels, video) != sizeof pixels)
                return 9;
            video_frames++;
        }
    }
    if (video && pclose(video))
        return 12;
    if (audio && fclose(audio))
        return 12;
    if (fclose(csv))
        return 12;
    fprintf(stderr, "END VIs=%u minFree=%u failedFrames=%u maxNodes=%u/%u missing=%u video=%zu audio=%zu\n",
            frame - start, min_free, failed_frames, max_nodes, node_capacity, missed, video_frames,
            audio_frames);
    FILE *proof = fopen("proof.json", "w");
    if (!proof)
        return 8;
    fprintf(proof,
            "{\"entrance\":%u,\"scene\":%u,\"startVI\":%u,\"vis\":%u,\"videoFrames\":%zu,\"audioFrames\":%zu,"
            "\"sampleCount\":%u,\"minFree\":%u,\"minLargest\":%u,\"maxRoom\":%u,\"failedFrames\":%u,"
            "\"missingFrameCallbacks\":%u,\"maxNodes\":%u,\"nodeCapacity\":%u,\"waterFrames\":%u,"
            "\"groundedVIs\":%u,\"wallVIs\":%u,\"exitScene\":%u}\n",
            entrance, scene, start, frame - start, video_frames, audio_frames, samples, min_free, min_largest,
            max_room, failed_frames, missed, max_nodes, node_capacity, water_frames, grounded_vis, wall_vis, arrived >= 60 ? next : 0xffff);
    fclose(proof);
    retro_unload_game();
    retro_deinit();
    free(data);
    return start && (!roundtrip || next == 0x6f) && (to ? arrived >= 60 : frame - start == total) && samples && !failed_frames && !missed ? 0 : 10;
}
