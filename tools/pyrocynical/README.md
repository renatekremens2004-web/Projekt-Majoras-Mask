# Source-Modell und N64-Konvertierung

Die bereitgestellten Originalarchive liegen in `assets`. Beide werden in denselben Eingabeordner entpackt: `models/` und `materials/` gehören nebeneinander. `read_source.py INPUT/extracted INPUT/converted` liest MDL 48, VVD und DX90-VTX, prüft die gemeinsamen Checksummen und wandelt die VTF-Texturen um. Die Standard-Körpergruppen sind ausgewählt; optionale Duplikate werden nicht mitgerendert.

`blender -b --factory-startup --disable-autoexec --python bake.py -- INPUT OUTPUT` übernimmt die originalen Gewichte und 64 Restknochen, reduziert auf 1.099 Dreiecke und backt acht Stand- und acht Laufphasen. `Pyrocynical-N64.blend` enthält beide zyklischen Rig-Aktionen; `frames.json` ist das native Zwischenformat. Die 64×64-CI4-Atlanten benutzen je 16 Farben; die Source-Augenprojektion ist durch UV-Koordinaten für die gelieferten Irisbilder ersetzt.

`install.py BASE ACTOR.o OUTPUT` hängt die Figur an den kumulativen Jabu-Raum an. Der dokumentierte Ausgang ist Commit `17ec8da`, ROM-SHA256 `a145034ced949818f2f55450de93818b9b59323e8731773df0ec78e8cbb24243`. Der Actor wird aus `../jabu-stomach/three_actor.c` für MIPS2/O32 ohne ABI calls und ohne Laufzeitbibliothek kompiliert. Rolle 14 ist die neue Figur. Alle bisherigen Raumdaten bleiben vor den angehängten Modellbanken bytegleich; nur der Actorlisten-Verweis wird geändert.

Im Spiel werden kompakte XYZ-/Normalen-Phasen in drei getrennte RSP-Puffer interpoliert. Die Source-Phong-Masken werden nicht als Transparenz interpretiert. Native Beleuchtung, OC-Zylinder, Bodenschatten, Wegpunkte, Anhalten in Links Nähe und allmählicher Animationswechsel sind im gemeinsamen Controller implementiert.

`qa_capture.c ROM TAG AUFNEHMEN FRAMES` lädt den nativen Kern und betritt den Raum über einen isolierten Startstand. Danach benutzt der Treiber nur den normalen Stick und Z; die Produktions-Spawnpunkte und die Kamerakoordinaten werden nicht geändert. Für die Kompilierung werden die bereits verwendeten Libretro-Header, der native Mupen-Kern und `../native-preview/native_hardware_720.h` benötigt. Die Aufnahmen sind gezielte Raum- und Animationsprüfungen, kein vollständiger Drei-Tage-Questdurchlauf.
