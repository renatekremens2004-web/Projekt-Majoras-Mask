/* Reuse the PAL GLideN64 capture and arena monitor. The only combat
 * fixture is the opening hit, before the original owl speech. */
#define main patrick_probe_main
#include "native_probe.c"
#undef main

int main(int argc, char **argv) {
    if (argc < 2)
        return 64;
    unsigned room = 5, scene = 0x49, entrance = 0x5460;
    int repeatSave = argc > 2;
    retro_set_environment(env);
    retro_set_video_refresh(vid);
    retro_set_audio_sample(samp);
    retro_set_audio_sample_batch(sound);
    retro_set_input_poll(poll);
    retro_set_input_state(input);
    retro_init();
    start_graphics();
    FILE *f = fopen(argv[1], "rb");
    fseek(f, 0, SEEK_END);
    size_t n = ftell(f);
    rewind(f);
    void *data = malloc(n);
    fread(data, 1, n, f);
    fclose(f);
    struct retro_game_info game = {.path = argv[1], .data = data, .size = n};
    if (!retro_load_game(&game))
        return 2;
    if (hardware.context_reset)
        hardware.context_reset();
    retro_set_controller_port_device(0, RETRO_DEVICE_JOYPAD);
    retro_run();
    ram = retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
    unsigned stage = 0, at = 0, save = 0x1e6ef0, hit = 0, repeated = 0, stageFrame = 0;
    unsigned failedClear = 0, finished = 0;
    for (frame = 0; frame < 6700; frame++) {
        unsigned p = frame > 120 ? play() : 0, pl = p ? r32(p + 0x1ccc) : 0;
        buttons = 0;
        stick_x = stick_y = right_x = right_y = 0;
        if (frame % 500 == 0)
            fprintf(stderr, "BOOT f=%u p=%x scene=%x room=%u stage=%u\n", frame, p, p ? r16(p + 0xa4) : 255,
                    p ? r8(p + 0x186e0) : 255, stage);
        if (p && stage == 0 && frame > 330) {
            w32(save + 0x1c, 1);
            w8(save + 0x22, 1);
            w16(save + 0x2a, 1);
            w8(save + 0x70, 0);
            w8(save + 0x20, 4);
            w8(save + 0x21, 0);
            w8(save + 5, 0);
            for (int j = 0; j < 5; j++)
                w32(save + 0x3ca0 + j * 4, 0);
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
            w8(save + 0x39, 0);
            w8(save + 0x40, 1);
            w8(save + 0x71, 1);
            w8(save + 0xa1, 0);
            w16(save + 0x34, 0x100);
            w16(save + 0x36, 0xe0);
            w16(save + 0x6c, 1);
            w32(save + 0xb8, 2 << 12);
            w8(save + 0xefa, 0xc0);
            w8(save + 0xefb, 7);
            if (repeatSave)
                w8(save + 0xf5a, 8);
            w16(p + 0x1887a, entrance);
            w8(p + 0x1887f, 2);
            w8(p + 0x18875, 20);
            stage = 1;
            stageFrame = frame;
        }
        if (p && n64_pointer(pl) && stage == 1 && r16(p + 0xa4) == scene && r8(p + 0x186e0) == room &&
            frame > stageFrame + 800 && r16(p + 0x810) == 0 && !r8(p + 0x18875)) {
            at = frame;
            stage = 2;
            capture = 1;
            video = popen(
                "ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 960x720 -framerate 50/3 -i "
                "pipe:0 -an -c:v libx264 -preset ultrafast -crf 20 -threads 2 -pix_fmt yuv420p native.mp4",
                "w");
            audio = fopen("audio.raw", "wb");
        }
        if (p && stage == 2) {
            unsigned dt = frame - at;
            if (room == 5) {
                for (int cat = 0; cat < 12; cat++)
                    for (unsigned q = r32(p + 0x1cb4 + cat * 12); n64_pointer(q); q = r32(q + 0x12c))
                        if (r16(q) == 0x65) {
                            if (dt % 100 == 0)
                                fprintf(stderr, "GEKKO f=%u state=%u scale=%.3f action=%x draw=%x AC=%x\n",
                                        frame, r8(q + 0x2b0), rf(q + 0x5c), r32(q + 0x188), r32(q + 0x13c),
                                        r8(q + 0x63d));
                            if (!hit && dt > 200 && (r8(q + 0x63d) & 1) && r16(p + 0x810) == 0) {
                                w32(q + 0x634, pl);
                                w32(q + 0x668, q + 0x644);
                                w32(q + 0x660, q + 0x62c);
                                w8(q + 0xb8, 1);
                                w8(q + 0xb9, 0);
                                w8(q + 0x63d, r8(q + 0x63d) | 2);
                                hit = 1;
                                fprintf(stderr, "FIXTURE native hit delivered\n");
                            }
                        }
            }

            unsigned guest = 0, gecko = 0, wiz = 0, owl = 0;
            for (int cat = 0; cat < 12; cat++)
                for (unsigned q = r32(p + 0x1cb4 + cat * 12); n64_pointer(q); q = r32(q + 0x12c)) {
                    switch (r16(q)) {
                    case 0x57:
                        guest = q;
                        break;
                    case 0x65:
                        gecko = q;
                        break;
                    case 0x15d:
                        wiz = q;
                        break;
                    case 0x52:
                        owl = q;
                        break;
                    }
                }
            unsigned e = gecko, st = guest + 0x1b0, phase = guest ? r32(st) : 0;
            if (owl && r32(owl + 0x1b0) == 9 && !repeated)
                repeated = frame;
            if (repeated && phase < 2) {
                unsigned passed = frame - repeated;
                if (passed > 20) {
                    float target = (passed / 100) % 2 ? 1070 : 1620;
                    toward(p, pl, target, (passed / 100) % 4 < 2 ? -2260 : -2740, 32000);
                    if (passed % 90 < 6)
                        buttons = 1;
                }
            }
            if (repeated && phase == 9) {
                stick_y = -26000;
                stick_x = 13000;
            }
            if (dt > 260 && r8(p + 0x1682e)) {
                if (phase == 3) {
                    static unsigned said = 0;
                    if (!said)
                        said = dt;
                    if (dt - said >= 127 && (dt - said - 127) % 127 < 6)
                        buttons = 1;
                } else if (dt % 80 < 6)
                    buttons = 1;
            }
            static unsigned done = 0, step = 0;
            if ((r32(p + 0x1e6c) | r32(p + 0x1e70)) & (1u << 5))
                failedClear++;
            if (phase == 9 && !wiz && gecko && r8(gecko + 0xb7) && !r8(pl + 0x394) && !r16(p + 0x810))
                finished++;
            if (phase == 9 && !done)
                done = dt;
            if (done && dt > done + 350)
                break;
            if (dt % 3 == 0) {
                unsigned act = wiz ? r16(wiz + 0x3b0) : 0;
                unsigned hits = guest ? r32(st + 960) : 0, frog = guest ? r32(st + 956) : 0;
                unsigned id = (phase << 24) | (hits << 16) | (frog << 8) | act;
                if (id != step || dt % 30 == 0) {
                    step = id;
                    fprintf(stderr,
                            "EVENT %u phase=%d frog=%d hits=%d action=%d alpha=%d yaw=%d update=%x flags=%x "
                            "ctrl=%d\n",
                            dt, phase, frog, hits, act, wiz ? r16(wiz + 0x3c2) : 0, wiz ? r16(wiz + 0xbe) : 0,
                            r32(e + 0x138), r8(save + 0xf5a), r8(pl + 0x394));
                }
            }
            if (dt % 30 == 0) {
                sample_memory(p);
                fprintf(stderr,
                        "T %d owl=%d phase=%d t=%d wiz=%x act=%d a=%d g=%x hp=%d b=%d y=%.1f drop=%d cam=%d "
                        "msg=%x/%x cs=%d link=%.0f/%.0f f=%x hp=%d\n",
                        dt, owl ? r32(owl + 0x1b0) : -1, phase, r32(st + 24), wiz, wiz ? r16(wiz + 0x3b0) : 0,
                        wiz ? r16(wiz + 0x3c2) : 0, r32(e + 0x188) - r32(r32(e + 0x140) + 16), r8(e + 0xb7),
                        r8(e + 0x2b0), rf(e + 0x28), r16(e + 0x2c2), r16(p + 0x810), r16(p + 0x16810),
                        r8(p + 0x1682e), r8(pl + 0x394), rf(pl + 0x24), rf(pl + 0x2c), r32(pl + 0xa6c),
                        r16(save + 0x36));
            }
        }
        run_frame();
    }
    fprintf(stderr, "FRAMES v=%zu a=%zu\n", video_frames, audio_frames);
    fprintf(stderr,
            "MEMORY samples=%u minFree=%u minLargest=%u arenaFailures=%u objectOverflowFrames=%u "
            "maxObjectsBytes=%u objectCapacity=%u\n",
            samples, min_free, min_largest, failed_frames, objectOverflowFrames, objectMaxUsed,
            objectCapacity);
    fprintf(stderr, "CHECK freeControl=%u badClear=%u\n", finished, failedClear);
    if (video)
        pclose(video);
    if (audio)
        fclose(audio);
    FILE *dump = fopen("ram.bin", "wb");
    fwrite(ram, 1, 0x800000, dump);
    fclose(dump);
    retro_unload_game();
    retro_deinit();
    return capture && !failedClear && finished > 30 && samples >= 3 && !failed_frames && !objectOverflowFrames
               ? 0
               : 70;
}
