# Three-chamber build

The production source is the published V10 build (`1b6d862f1cff61ab1ca6b6ae1e74c1a1d69cc7b31cfb1f157402f1b8f24d5e8b`). Preserve the shared workspace's unrelated work.

Prepared inputs are saved in `/workspace/shared/builds/Jabu-Drei-Maegen/working-inputs/`: the original mouth room and scene, the supplied OoT room 9 and its scene, original Raab/squid/skeleton/bones geometry, the two installed props and the deferred Vader source, native music, navigation, and compiled objects. Full source-game ROMs are not committed. `new_props.json` and `swamp-navigation.bin` preserve the new prepared assets in the repository as well.

Build in this order, with the original project Python dependencies available (`mido` for MIDI processing, `ndspy` for DS extraction, Pillow/numpy for source preparation):

```sh
python tools/jabu-stomach/three_build.py V10.z64 room-update.z64 WORK_INPUTS
python tools/coast-spiders/refresh_swamp.py room-update.z64 WORK_INPUTS/swamp.o WORK_INPUTS/nav.bin final.z64
```

`WORK_INPUTS` contains `actor.o`, `props.json`, `props-original.json`, `mouth-room.bin`, `mouth-scene.bin`, `oot-room9.bin`, `oot-scene.bin`, and `music/Bull-Worm-MM.aseq`. The room bank is uncompressed so native DMA supports its three independently streamed subranges. The German message bank keeps its original virtual base and remains uncompressed because messages load by subrange. The expanded message table's four native references are updated. The persistent music controller is deduplicated when room 0 reloads and restores the original sequence/font references on scene exit.

Compile `three_actor.c` to `actor.o` and `../layton/actor.c` to `swamp.o`, using the existing MIPS2/o32/hard-float, no-abicalls, static, freestanding compiler workflow. The compiler command used in this workspace:

```sh
ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global /tmp/brundle-zig/ziglang/zig -cc1 -triple mips-unknown-unknown -target-cpu mips2 -target-abi o32 -mfloat-abi hard -target-feature -soft-float -target-feature +noabicalls -mrelocation-model static -emit-obj -O2 -ffreestanding -fno-jump-tables -Wno-incompatible-pointer-types-discards-qualifiers -o actor.o -x c tools/jabu-stomach/three_actor.c
```

Source preparation:

```sh
python tools/jabu-stomach/extract_bull_worm.py SOURCE.nds MUSIC_DIRECTORY
seq64_console in=MUSIC_DIRECTORY/Bull-Worm-Original.mid out=MUSIC_DIRECTORY/Bull-Worm-Source.mus abi=zelda dialect=communitymusic mastervol=64
python tools/jabu-stomach/arrange_bull_worm.py MUSIC_DIRECTORY
seq64_console in=MUSIC_DIRECTORY/Bull-Worm-MM.mus out=MUSIC_DIRECTORY/Bull-Worm-MM.aseq abi=zelda dialect=communitymusic
python tools/coast-spiders/build_swamp_navigation.py V10.z64 NAV_DIRECTORY
blender -b --python tools/jabu-stomach/bake_new_props.py -- WORK_INPUTS
```

The Blender preparation expects the supplied archives extracted below `WORK_INPUTS/input/{tv,woody,vader}` in their original directory structure. It preserves supplied textures and uses 30 TV triangles and 521 Woody triangles. The reduced 279-triangle Vader source is preserved for later but no Vader display list or actor is installed. Coordinates use 1/16 units for the tiny props; the actor scale is correspondingly 1/16. No substitute character models are generated.

The original MIDI exporter preserves all 1,385 note events. Arrangement assigns MM font 3 melodic programs and font 32 drums; channel 3 is the hat pulse, channel 8 the drum kit. Fix the MIDI importer's rounded tempo from 89 to 90 and replace its empty `loopEnd` section with a jump to `loopStart`. Preserve the 3,840-tick loop. The standalone MIDI requires its supplied SoundFont for original DS program sounds.

Native regression captures are in `tools/native-preview`: `jabu_three_capture.c`, `swamp_navigation_capture.c`, `bull_worm_capture.c`, and `jabu_prop_inspection.c`. They are libretro/EGL controller harnesses, not fabricated renders. Test fixture setup happens before recording; the recorded movement and viewing use normal controller inputs. The three-day route validates room IDs 0/1/2, both hint IDs, the return path, allocation status, and music alias restoration. The separate bow test verifies five original token flags. All 141 compressed guide page ranges and unrelated DMA files are compared against V10. A second build produced the same room-update and final ROM bytes.

Cumulative patch generation uses the existing `layton.patch.expanded_patch` workflow and fully reapplies the patch to the clean PAL Rev. 1 source before publication. Source SHA256: `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Do not publish full ROMs.
