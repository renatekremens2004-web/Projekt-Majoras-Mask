Native captures use Mupen64Plus Next as a libretro core with its libretro headers, EGL/OpenGL and ffmpeg. Each capture must run in its own output directory because files use fixed names. No ROM/core is included.

Compile e.g.:

```sh
gcc -O2 -rdynamic -I/path/to/libretro/include -Itools/native-preview \
 tools/native-preview/coast_spider_capture.c /path/to/mupen64plus_next_libretro.so \
 -l:libEGL.so.1 -l:libGL.so.1 -lm -ldl -o /tmp/coast-capture
```

Generate the separate capture-start ROMs:

```sh
python tools/native-preview/spider_fixtures.py production.z64 /tmp/capture-fixtures
```

Run coastal captures with variant flags15(Granny),16(Anaconda),18(black). Swamp variant1 selects the giant. Example, from a dedicated writable directory:

```sh
LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 /tmp/coast-capture \
 /tmp/capture-fixtures/Kueste-Granny.z64 15 1 12500 >run.log 2>&1
```

The Jabu seam test uses a separate production copy whose scene1 start position is(0,−200,650); entry yaw is the production180-degree packed value. Run with `JABU_INSIDE=1`, day1, record1, max3700. It records the actual controller walk down and back, closes the recording, then tests scene destruction and music-table restoration with a transition to the coast. Exit0 requires stage7, observed private music, restoration and no failed allocator/frame checks. This fixture has no exterior-entry or slick-strip-counter assertion; those belong to the separate original full-route harness.
