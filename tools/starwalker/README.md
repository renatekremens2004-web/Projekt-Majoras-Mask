# Original Starwalker in Majora's Mask (PAL Rev. 1)

Native guest using the supplied seven-bone model from the OoT hack's
`Merzen_Deltarune_V52_Quellen_Patch.zip` (`models/starwalker-v51/role_0.inc.c`).
565 triangles, CI4 64×64 texture, original outline and proportions, 42 world-unit height.

Eleven placements in ten destinations: Woodfall, Snowhead, Great Bay, normal and
inverted Stone Tower, Beneath the Well, both Spider Houses, Secret Shrine, Moon meadow and Pirates’ Fortress.
The inverted actor stands with his feet on the real low ceiling of the entrance
corridor. It is a separate scene-specific placement; reverting the temple restores
the normal version. Both are friendly, animated, repeatably talkable NPCs.

The original OoT lines and pause were consulted. Moon reuses the original tree
line. The Well uses the requested “Those mummies are pissing me off.” Other lines
refer to water, ice, a stone face, the inverted ceiling, spiders, webs and ghosts.
All end with “I'm the original      Starwalker”, with a native 24-frame text delay
before his name. No rewards or save bits are added.

The original room display lists, collision, actor lists, objects, puzzles, token
flags and entrances remain. Each room gains its guest entry and about 37 KiB of
room-local mesh/idle poses. One shared 1.8 KiB overlay uses unused actor ID 0x42
and a previously deleted DMA row (1572), preserving the full DMA table boundary.
Runtime collider storage and script state have separate allocations (instance 0x1B0).

Build from the cumulative Jabu-Rund-MM-Stimmen release (SHA-256 recorded by the
build script), with the existing repository tooling, Zig MIPS compiler and native
GBI headers available:

```
python tools/starwalker/build.py /path/to/cumulative-base.z64 /tmp/starwalker-build
```

The generated ROM is private working output. Distribute only the cumulative BPS
patch against an unmodified European Rev. 1 ROM. Do not upload ROMs.


## Native lighting correction

The supplied original C model is retained unchanged. `lighting.py` derives
angle-weighted vertex normals from its existing 565 triangles, welding only
identical position/UV combinations so the outline stays separate. The build
enables native G_LIGHTING. Mesh positions, UVs, palette, culling and topology
remain unchanged. MM already binds the actor’s ambient, directional and nearby
legacy point lights before its draw callback; the material now uses them.
Fog remains native. There is no emissive multiplier or fixed brightness floor.
The inverted pose rotates its normals along with the character.

The Pirates’ Fortress placement uses all three room actor lists and updates
all corresponding scene room references. Existing guards and paths are intact.
Its dialogue is “Those pirates are pissing me off.”
