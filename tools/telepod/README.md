# Telepod-Werkzeuge

`build.py BASE_ROM ASSET_DIRECTORY OUTPUT_DIRECTORY` ergänzt ausschließlich die Doctor-Korrektur-3-ROM. Der Eingangshash wird geprüft. Actor `0030`, DMA `1571`, ist in der Basis unbenutzt. Das zusätzliche Overlay ist relativ adressiert und enthält sieben mechanische Modellteile, die Fliege, Texturpalette und 98 Posen mit je acht Matrizen. Die Instance-Größe ist `0x5C0`; beide Matrixpuffer liegen vollständig in dieser Instanz.

`sh tools/telepod/compile.sh` erzeugt das MIPS-Objekt. `ZIG` kann auf eine andere kompatible Zig-Installation zeigen. Das eingefrorene Modell liegt in `assets/Telepod`, daher ist Blender für einen normalen ROM-Build nicht nötig.

`bake.py` wird über Blender aufgerufen und erhält als letzte drei Argumente die gelieferte `telepod6.blend`, die Brundle-DAE und einen Ausgabeordner. Die DAE wird explizit samt UV-Daten importiert. Das Scan-Bild wird neben der DAE mit gleicher Basis und `.jpg` erwartet. Das Foto muß für den ROM-Build zusätzlich als `fly.jpg` im Assetordner liegen. Das Skript führt keine eingebetteten Quellskripte aus.

`mesh.convert(..., shared_joints=False)` verhindert beim mechanischen Modell, daß deckungsgleiche Punkte unterschiedlicher beweglicher Teile miteinander verschweißt werden. Der bisherige Doctor verwendet unverändert die gemeinsame Joint-Zuordnung.

`room.py` filtert lokale Möbel-Dreiecke im östlichen Wandbereich, erhält strukturelle Boden-/Wand-/Deckenflächen und verwendet denselben Bereich für die Kollision. Die Actorlisten bleiben mit allen alten Einträgen erhalten; nur der Telepod kommt hinzu. Das Hinterzimmer wird nicht geändert.

`python3 tools/telepod/test.py BASE_ROM BUILD_DIRECTORY` prüft die tatsächlichen ROM-Daten und führt den kompilierten MIPS-Code mit Unicorn aus. `export.py` erzeugt und prüft Update und kumulativen BPS-Patch.

`preview.c` steuert den Emulator über Controller-Eingaben. Nach dem Öffnen läuft Link wieder durch den freien Gang. Tageszeit, Gestalt und Anfangseinstieg sind gesetzte Testbedingungen. Kamera und Figurenpositionen werden während der Aufnahme nicht überschrieben. `MM_PREVIEW_SEED` bezeichnet den lokalen Emulator-Testspielstand. Die Libretro-/EGL-Aufnahme entspricht den bisherigen Doctor-Aufnahmen.

Zustand: ActorContext.sceneFlags.switches[1], Bit 31, ist Schalter 63 der Laden-Szene. Er wird erst nach Ende des Fallens gesetzt. Der normale Zyklusmechanismus speichert ihn beim Szenenwechsel und löscht ihn beim Zeitreset. Es wird kein zusätzlicher globaler Save-Bereich belegt.
