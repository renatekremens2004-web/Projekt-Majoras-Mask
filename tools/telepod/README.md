# Telepod-Werkzeuge

`build.py BASE_ROM ASSET_DIRECTORY OUTPUT_DIRECTORY` ergänzt ausschließlich die Doctor-Korrektur-3-ROM. Der Eingangshash wird geprüft. Actor `0030`, DMA `1571`, ist in der Basis unbenutzt. Das zusätzliche Overlay ist relativ adressiert und enthält sieben mechanische Modellteile, die Fliege, Texturpalette und 98 Posen mit je acht Matrizen. Die Instance-Größe ist `0x5C0`; beide Matrixpuffer liegen vollständig in dieser Instanz.

`sh tools/telepod/compile.sh` erzeugt das MIPS-Objekt. `ZIG` kann auf eine andere kompatible Zig-Installation zeigen. Das eingefrorene Modell liegt in `assets/Telepod`, daher ist Blender für einen normalen ROM-Build nicht nötig.

`bake.py` wird über Blender aufgerufen und erhält als letzte drei Argumente die gelieferte `telepod6.blend`, die Brundle-DAE und einen Ausgabeordner. Die DAE wird explizit samt UV-Daten importiert. Das Scan-Bild wird neben der DAE mit gleicher Basis und `.jpg` erwartet. Das Foto muß für den ROM-Build zusätzlich als `fly.jpg` im Assetordner liegen. Das Skript führt keine eingebetteten Quellskripte aus.

`mesh.convert(..., shared_joints=False)` verhindert beim mechanischen Modell, daß deckungsgleiche Punkte unterschiedlicher beweglicher Teile miteinander verschweißt werden. Der bisherige Doctor verwendet unverändert die gemeinsame Joint-Zuordnung.

`room.py` filtert lokale Möbel-Dreiecke im östlichen Wandbereich, erhält strukturelle Boden-/Wand-/Deckenflächen und verwendet denselben Bereich für die Kollision. Die Actorlisten bleiben mit allen alten Einträgen erhalten; nur der Telepod kommt hinzu. Das Hinterzimmer wird nicht geändert.

`python3 tools/telepod/test.py BASE_ROM BUILD_DIRECTORY` prüft die tatsächlichen ROM-Daten und führt den kompilierten MIPS-Code mit Unicorn aus. `export.py` erzeugt und prüft Update und kumulativen BPS-Patch.

`preview.c` steuert den Emulator über Controller-Eingaben. Nach dem Öffnen läuft Link wieder durch den freien Gang. Tageszeit, Gestalt und Anfangseinstieg sind gesetzte Testbedingungen. Kamera und Figurenpositionen werden während der Aufnahme nicht überschrieben. `MM_PREVIEW_SEED` bezeichnet den lokalen Emulator-Testspielstand. Die Libretro-/EGL-Aufnahme entspricht den bisherigen Doctor-Aufnahmen.

Zustand: ActorContext.sceneFlags.switches[1], Bit 31, ist Schalter 63 der Laden-Szene. Er wird erst nach Ende des Fallens gesetzt. Der normale Zyklusmechanismus speichert ihn beim Szenenwechsel und löscht ihn beim Zeitreset. Es wird kein zusätzlicher globaler Save-Bereich belegt.


## Aktuelle Originalmodell-Anpassung

`blender -b --disable-autoexec --python tools/telepod/bake_original.py -- SOURCE_BLEND OUTPUT_DIRECTORY` liest ausschließlich die gelieferte `telepod6.blend`. Die Quelle liegt unverändert in `assets/Telepod/source/telepod.zip`.

Das Skript erhält die sieben Originalteile und die Quellanimation, führt doppelte Punkte zusammen, vereinfacht annähernd ebene Flächen mit 24 Grad Toleranz (Materialgrenzen und offene Ränder bleiben geschützt) und entfernt konservativ vollständig verdeckte Dreiecke. Außen- und Innenansichten in geschlossener/geöffneter Originalpose bestimmen die Sichtbarkeit. Alle exportierten Positionen stammen aus der Quelle; neue Ersatzteile werden nicht konstruiert. Blender-Nodes liefern die wirklichen Materialfarben. Die N64-Palette verwendet Quellfarben, Rauheit und eine vereinfachte Glanzberechnung, damit die dunklen Originalmaterialien im Laden erkennbar bleiben.

`test_original.py ASSET_DIRECTORY SOURCE_BLEND` prüft Quellhash, Eckpunktherkunft und 16 Silhouettenansichten. Die dafür benötigte `comparison-input.json` erzeugt der Bake im Ausgabeordner. `test_mechanics.py ORIGINAL_V1_BUILD NEW_BUILD` vergleicht den kompilierten Interaktionscode, die Raumänderungen und alle 784 gespeicherten Matrizen gegen die erste Fassung mit Originalmodell.

`space.py` schafft erforderlichen zusammenhängenden ROM-Platz durch bytegleiche physische Verlegung gewöhnlicher DMA-Dateien. Der Plan nutzt ausschließlich vorher geprüft leere Lücken, erhält virtuelle Adressen und prüft jeden verlegten Inhalt. Die gesamte ROM-Inhaltsprüfung muß anschließend unveränderte Nutzdaten bestätigen.

`export.py DOCTOR_CORRECTION3 NEW_ROM PREVIOUS_TELEPOD_ROM Telepod-Originalmodell` erstellt zusätzlich das Update von der zuletzt gelieferten N64-Neubau-ROM zur neuen Originalmodell-ROM. Der dritte optionale Parameter von `package.py` bestimmt den Namen der versionierten MP4-ZIP.

Die früheren prozeduralen Kapsel-Generatoren und deren aktive Blender-Datei wurden entfernt. `bake.py` und `telepod-reduced.blend` beschreiben den ersten, verworfenen Reduktionsversuch am Original; aktuelle Eingabe ist die eingefrorene `pod.json` aus `bake_original.py` und `telepod-original-n64.blend`.
