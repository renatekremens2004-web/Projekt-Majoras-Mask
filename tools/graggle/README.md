# Graggle im Sumpf

Das vom Nutzer gelieferte OBJ wird reduziert und mit einem eigenen kompakten Sechs-Knochen-Rig versehen. Quelle: **Hell Inspector & Hawkodile**, Bearbeitung **BoyOHBoy**, aus `Graggle (The Simpsons Game Style)`. Das unveränderte Quellarchiv liegt unter `assets/Graggle-Original.zip`. Die darin enthaltenen Credits bleiben erhalten.

- https://www.vg-resource.com/user-39500.html
- https://www.models-resource.com/submitter/Hawkodile/

Das Original hat 7.948 Dreiecke. Der Blender-Export hat 1.234, die native Bank nach Entfernen degenerierter Dreiecke 1.214. Die winzigen originalen Pupillen bleiben separat erhalten, um beim Reduzieren nicht in den weißen Augenflächen zu verschwinden. Normale, Materialfarben und sechs starre Gelenkgruppen werden exportiert. Idle und Talk bewegen Kopf, Oberkörper und Arme; Walk ist zusätzlich im bearbeitbaren Rig vorhanden.

`actor.c` verwendet den normalen Gesprächsablauf, native Objektkollision, Bodenkontakt, Schatten und Raumlicht. Graggle steht auf der trockenen Fläche unterhalb des Hexenhauses in beiden Zuständen des Südlichen Sumpfes (Szenen 0x45 und 0x00, Raum 2, Position 3800/15/-1300). Kein bestehender Bewohner wird ersetzt. Die deutsche Text-ID ist 0x2F9E.

```sh
blender -b --factory-startup --disable-autoexec --python tools/graggle/rig.py -- entpackte_quelle build/graggle-rig
python tools/graggle/build.py vorher.z64 build/graggle-rig build/graggle
python tools/graggle/validate.py vorher.z64 build/graggle/final.z64 build/graggle/erhalt.json
```

Für einen Build mit den beigelegten Exportdaten kann `tools/graggle` direkt als Rig-Verzeichnis verwendet werden. Basis ist der kumulative Projektstand mit SHA256 `e3d0ffef4f266060e9aac4222619b4e226226d7774eafbe9c64d55e7272f94b5`. Benötigt werden die bestehenden Projektwerkzeuge, Python mit Pillow sowie der im Buildskript angegebene Zig-MIPS-Compiler. `native_test.c` verwendet Mupen64Plus Next, normale Controller-Eingaben und die native Spielkamera. Der Teststart benutzt den vorhandenen Eingang aus den Wäldern der Mysterien; Produktions-Spawns werden nicht geändert.

Die Overlay-Erweiterung erhält alle vier bestehenden Actor-Unterbereiche in DMA 8 und aktualisiert jeden ihrer VROM-Verweise. Die deutsche Bank behält ihren VROM-Anfang; alte Texte bleiben bytegleich. Die Prüfung kontrolliert außerdem alle übrigen DMA-Dateien und die ursprünglichen Actorlisten beider Sumpfzustände.
