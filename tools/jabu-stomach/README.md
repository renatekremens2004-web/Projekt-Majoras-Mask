# Jabu-Jabus Magen

Die spielbare Fassung baut auf der Oggy-Quest für PAL Rev. 1 auf. Jabu steht am Meeresgrund der Schädelküste. In Zora-Form führt der Weg durchs geöffnete Maul. Der vorhandene innere Mundraum aus Test 69 mit Zähnen, Rachen und Wasserbecken liegt vor der Kammer. Der Rachen geht in die Rutsche zum Magen über. Die Seiten haben normalen Halt und führen zum Ausgang.

Die Kammer verwendet Raum 9 aus der bereitgestellten europäischen Ocarina-of-Time-ROM. Das ist der Raum mit den vier Stachelrochen und der Bumerangtruhe. Die Geometrie, CI8-Textur, Palette und Matrizen der wabernden Raumteile stammen aus dieser Datei. Für MM werden der Raum gedreht, auf 70 Prozent verkleinert und die Matrizenadressen angepasst. Der ursprüngliche Eingangsgang wird zur Rutsche hin angehoben. Die Gegner, die Truhe und die ursprünglichen Rätselschalter sind entfernt. Der angefügte Zugang verwendet die Originaltextur der Kammer.

An Tag 1 stehen das konvertierte Stefan-Raab-Modell aus der bereitgestellten 3DS-Fassung und der mitgelieferte Tintenfisch in der Kammer. Raab kann angesprochen werden. Das Parodiegespräch beginnt mit „Jaa, meine Damen und Herren. Ich bin hier in so einer Art Wal.“ An Tag 2 liegt das Modell aus low-poly-psx-skeleton.zip an seiner Position. Die Körperlänge beträgt wie Raabs Modellhöhe 68 Spieleinheiten. An Tag 3 liegen dort die einzelnen Knochen aus dem mitgelieferten King's-Field-Paket. Die Modelle werden beim Zeichnen nach dem Spieltag ausgewählt.

## Build

Verwende die Originaldatei Ctr/Characters/Raab/Raab.gr2 aus dem RomFS des bereitgestellten 3DS-Archivs. Lege ihr die Originaltexturen in Textures/ bei. Das Konvertierungsskript verwendet Pillow und texture2ddecoder.

```sh
blender -b --python-exit-code 1 -P tools/jabu-stomach/bake.py -- \
  squid.gltf Skeleton.glb skeletonboneshards.obj /tmp/jabu-props.json
python3 tools/jabu-stomach/raab.py Raab.gr2 /tmp/jabu-props.json /tmp/jabu-models.json
zig -cc1 -triple mips-unknown-unknown -target-cpu mips2 -target-abi o32 \
  -mfloat-abi hard -target-feature -soft-float -target-feature +noabicalls \
  -mrelocation-model static -emit-obj -O2 -ffreestanding -fno-jump-tables \
  -o /tmp/jabu-actor.o -x c tools/jabu-stomach/actor.c
python3 tools/jabu-stomach/install.py Oggy-PAL11.z64 /tmp/jabu-models.json \
  /tmp/jabu-actor.o PAL_REVISION_1.z64 Oggy-Don-Gero-PAL11.bps /tmp/jabu-build \
  --oot OCARINA_OF_TIME_PAL_10.zip
```

Der erzeugte BPS ist kumulativ und wird auf eine saubere europäische Majora’s-Mask-ROM, Revision 1, angewendet. Die Quelldateien und die gepatchte ROM bleiben im lokalen Workspace.

Die Videoansichten der drei Tage werden aus getrennten Emulatorläufen zusammengesetzt. Für diese Ansichten steht die Kamera im Raum fest. Die Aufnahme mit Raabs Gespräch und die Aufnahme des Zugangs verwenden die Spielkamera.
