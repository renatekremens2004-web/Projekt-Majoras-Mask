# Original Starwalker in MM (European Rev. 1)

Uses the supplied OoT hack's seven-bone `models/starwalker-v51/role_0.inc.c`
from `Merzen_Deltarune_V52_Quellen_Patch.zip`: 565 triangles, CI4 64×64 atlas,
42 world-unit height. Original topology, proportions, UVs and palette are retained.
One shared actor (ID 0x42, DMA 1572) serves eleven placements at ten destinations.

| Destination | Scene / room | Position | Complaint |
|---|---|---|---|
| Woodfall, poison-water lily room | 0x1B / 5 | 1290,-1185,600 | Those flesh eating plants are pissing me off. |
| Snowhead, platform before Wizrobe door | 0x21 / 4 | -620,600,-20 | This wizard guy is pissing me off. |
| Great Bay, inner pipe room mezzanine | 0x49 / 12 | -250,630,-1750 | Those pipes are pissing me off. |
| Stone Tower, three mirrors | 0x16 / 7 | 1150,-20,-2220 | Those mirrors are pissing me off. |
| Inverted Stone Tower, bridge underside | 0x18 / 8 | 0,190,-2140 | Defying gravity is pissing me off. |
| Beneath the Well, mummy section | 0x4B / 5 | -240,0,-2520 | Those mummies are pissing me off. |
| Swamp Spider House, inner room | 0x27 / 2 | 270,180,-1380 | That giant spider that hides in this place is pissing me off |
| Oceanside Spider House, library | 0x28 / 2 | -570,180,-895 | Those spiders are still pissing me off |
| Secret Shrine, inner hub walkway | 0x60 / 1 | -45,0,720 | Those random things that look like pretzels and are hanging everywhere are pissing me off. |
| Moon meadow | 0x67 / 0 | -550,-95,-450 | This surreal meadow inside the moon is pissing me off. |
| Pirates' Fortress, courtyard ledge | 0x14 / 0 | 1810,-80,650 | Those pirates are turning me on. |

Every complaint ends with `I'm the original      Starwalker`; a native 24-frame
text pause precedes his name. Long lines wrap using the native font widths.
There are no rewards or save bits. All original enemies, puzzles, objects, paths,
collision, entrances and player spawns are retained. The guest is added to each
applicable alternate actor list and all scene references to its room are updated.

The inverted actor stands upside down against the actual bridge ceiling in room 8
at Y=190, above the floor at Y=60. His feet touch its underside. Floor information
is refreshed for shadows while ceiling height is retained; the cylinder shifts
down 40 units to match his inverted body. Only this conversation adjusts the
native KeepOn3 instance target to the guest and uses a 45-degree field of view;
other conversations and global camera settings are unchanged. Reverting the temple
loads the separate normal placement and dialogue. Nearby guests turn gradually
toward Link, synchronizing world and shape yaw for the native conversation camera.

## Rendering and memory

`lighting.py` derives angle-weighted normals from the existing triangles and enables
G_LIGHTING. Native ambient, directional and nearby point lights, fog and shadows
are used. There is no emissive multiplier or brightness floor. The inverted pose
rotates the normals with the model. Idle animation uses seven bones and 32 poses.
Each affected room gains about 37 KiB; the shared overlay is about 2 KiB and its
instance is 0x1B0 bytes. No extra object-bank slot is consumed.

`object_budget.py` repairs the existing object-pool hook's continuation and reserves
1600 KiB for Great Bay, Snowhead and inverted Stone Tower. The previous 1380 KiB
reservation was too small for the existing heavy temple banks, even without the
guest. Other native scene budgets are preserved. No original objects are removed.
Native tests monitor both allocator failures and requested object-buffer bounds.
The Snowhead test talks before the door and then opens it and enters room 6;
rooms 4 and 6 are both observed, with 628128 bytes minimum free and no overflow.

## Reproduction

Build from cumulative Jabu V9 (SHA256
`027cf82cef6e5f031221890d09038f6fdbe39f4a89abef767aab217f5ce74b37`),
using the repository's existing PAL tooling, Zig MIPS compiler and GBI headers:

```
python tools/starwalker/build.py /path/to/jabu-v9.z64 /tmp/starwalker-build
python tools/starwalker/verify.py /path/to/jabu-v9.z64 /tmp/starwalker-build/final.z64 /tmp/starwalker-build/build.json /tmp/starwalker-build/validation.json
```

The combined release subsequently replaces only the Jabu music stream using
`tools/jabu-stomach/update_synth_stream.py` and the Intro/Bass render. Preserve the
Legato render's late high-voice stem when reproducing `bull_worm_intro.py`.
Private fixture spawns and capture preparation are provided in the source ZIP;
these are not installed into the production patch. Distribute the cumulative BPS
against a clean European Rev. 1 ROM. Do not upload ROMs.

## Placement regression checks

`placement_checks.py ROM BUILD.json OUTPUT.json` checks all six revised placements
against native scene collision, using a conservative 22-unit rotating model radius
and the full 42-unit height. It verifies floor or ceiling contact and wall clearance.
The library position also has more than 95 units clearance from both spiders’
complete 70-unit patrol bounds, allowing 110 units for legs and 22 for Starwalker.
Woodfall room 5 contains four original En_Raf carnivorous lilies (actor 0x13A);
their native behaviour ignores Deku Link and grabs other player forms. No enemy
is removed. The Swamp Spider House guest in room 2 warns about the giant in
room 5, which is reached later. The Oceanside library retains both moving spiders.
