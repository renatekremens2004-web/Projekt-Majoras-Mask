# Oggy in der Bergsiedlung

Im Winter ersetzt Oggy den frierenden Don-Gero-Goronen an dessen ursprünglicher Position. Für die Zitterbewegung wird das mitgelieferte Mixamo-Rig verwendet. Das N64-Modell hat rund 1.000 Dreiecke und teilt die Geometrie zwischen allen Posen. Taja sagt, dass Oggy ziemlich hungrig aussieht, und übernimmt seine weiteren Dialoge.

Das mitgelieferte Hühnchen ersetzt das Modell des tragbaren Felsenfilets. Aufheben und Rollen verwenden den ursprünglichen Gegenstands-Akteur. Der Fütterungsablauf und die Belohnung verwenden weiterhin den nativen Quest-Akteur.

## Build

Als Grundlage dient die Fassung **Brundle-Labor-Neuer-Standort** für die europäische Revision 1. Oggys FBX liegt im inneren ZIP von `oggy.zip`. Die GLTF-Datei des Hühnchens muß neben der mitgelieferten BIN-Datei und den Texturen liegen.

```sh
blender -b --python-exit-code 1 -P tools/oggy/bake.py -- \
  Oggy.fbx Oggy_MAT_baseColor.png Chicken.gltf /tmp/oggy-models.json
zig -cc1 -triple mips-unknown-unknown -target-cpu mips2 -target-abi o32 \
  -mfloat-abi hard -target-feature -soft-float -target-feature +noabicalls \
  -mrelocation-model static -emit-obj -O2 -ffreestanding -fno-jump-tables \
  -o /tmp/oggy-actors.o -x c tools/oggy/actors.c
python3 tools/oggy/install.py BRUNDLE_LABOR_NEUER_STANDORT.z64 \
  /tmp/oggy-models.json /tmp/oggy-actors.o PAL_REVISION_1.z64 \
  Brundle-Labor-Neuer-Standort.bps /tmp/oggy-build
```
