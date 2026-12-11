# Original Starwalker in MM (European Rev. 1)

Uses the supplied OoT hack's seven-bone `models/starwalker-v51/role_0.inc.c`
from `Merzen_Deltarune_V52_Quellen_Patch.zip`: 565 triangles, CI4 64×64 atlas,
42 world-unit height. Original topology, proportions, UVs and palette are retained.
One shared actor (ID 0x42, DMA 1572) serves eleven placements at ten destinations.

| Destination | Scene / room | Position | Complaint |
|---|---|---|---|
| Woodfall, plant room | 0x1B / 3 | -1110,-1185,-780 | Those flesh eating plants are pissing me off. |
| Snowhead, platform before Wizrobe door | 0x21 / 4 | -610,600,50 | This wizard guy is pissing me off. |
| Great Bay, waterwheel and pipes | 0x49 / 0 | -560,105,90 | Those pipes are pissing me off. |
| Stone Tower, three mirrors | 0x16 / 7 | 1150,-20,-2220 | Those mirrors are pissing me off. |
| Inverted Stone Tower, interior platform | 0x18 / 2 | -1540,-252,-1280 | Defying gravity is pissing me off. |
| Beneath the Well, mummy section | 0x4B / 5 | -240,0,-2520 | Those mummies are pissing me off. |
| Swamp Spider House, inner room | 0x27 / 2 | 270,180,-1380 | Those spiders are pissing me off. |
| Oceanside Spider House, library | 0x28 / 2 | -1080,180,-900 | Those spiderwebs are pissing me off. |
| Secret Shrine, inner hub walkway | 0x60 / 1 | -45,0,720 | Those random things that look like pretzels and are hanging everywhere are pissing me off. |
| Moon meadow | 0x67 / 0 | -550,-95,-450 | This surreal meadow inside the moon is pissing me off. |
| Pirates' Fortress, courtyard ledge | 0x14 / 0 | 1810,-80,650 | Those pirates are turning me on. |

Every complaint ends with `I'm the original      Starwalker`; a native 24-frame
text pause precedes his name. Long lines wrap using the native font widths.
There are no rewards or save bits. All original enemies, puzzles, objects, paths,
collision, entrances and player spawns are retained. The guest is added to each
applicable alternate actor list and all scene references to its room are updated.

The inverted actor visibly hovers upside down above an interior platform. His
floor information is refreshed for shadows while his height is retained; the
cylinder shifts down 40 units to match his inverted body. Reverting the temple
loads the separate normal placement and dialogue. Nearby guests turn gradually
toward Link, synchronizing world and shape yaw for the native conversation camera.

## Rendering and memory

`lighting.py` derives angle-weighted normals from the existing triangles and enables
G_LIGHTING. Native ambient, directional and nearby point lights, fog and shadows
are used. There is no emissive multiplier or brightness floor. The inverted pose
rotates the normals with the model. Idle animation uses seven bones and 32 poses.
Each affected room gains about 37 KiB; the shared overlay is about 1.9 KiB and its
instance is 0x1B0 bytes. No extra object-bank slot is consumed.

`object_budget.py` repairs the existing object-pool hook's continuation and reserves
1600 KiB for Great Bay, Snowhead and inverted Stone Tower. The previous 1380 KiB
reservation was too small for the existing heavy temple banks, even without the
guest. Other native scene budgets are preserved. No original objects are removed.
Native tests monitor both allocator failures and requested object-buffer bounds.
The Snowhead test talks before the door and then opens it and enters room 6;
rooms 4 and 6 are both observed, with 628240 bytes minimum free and no overflow.

## Reproduction

Build from cumulative Jabu V9 (SHA256
`027cf82cef6e5f031221890d09038f6fdbe39f4a89abef767aab217f5ce74b37`),
using the repository's existing PAL tooling, Zig MIPS compiler and GBI headers:

```
python tools/starwalker/build.py /path/to/jabu-v9.z64 /tmp/starwalker-build
python tools/starwalker/verify.py /path/to/jabu-v9.z64 /tmp/starwalker-build/final.z64 /tmp/starwalker-build/build.json /tmp/starwalker-build/validation.json
```

The combined release subsequently replaces only the Jabu music stream using
`tools/jabu-stomach/update_synth_stream.py` and the Focus render. Preserve the
Legato render's late high-voice stem when reproducing `bull_worm_focus.py`.
Private fixture spawns and capture preparation are provided in the source ZIP;
these are not installed into the production patch. Distribute the cumulative BPS
against a clean European Rev. 1 ROM. Do not upload ROMs.
