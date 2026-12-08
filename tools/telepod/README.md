# Telepod-Werkzeuge

`build.py BASE_ROM ASSET_DIRECTORY OUTPUT_DIRECTORY` ergänzt ausschließlich die Doctor-Korrektur-3-ROM. Der Eingangshash wird geprüft. Actor `0030`, DMA `1571`, ist in der Basis unbenutzt. Das zusätzliche Overlay ist relativ adressiert und enthält sieben mechanische Modellteile, die Fliege, Texturpalette und 98 Posen mit je acht Matrizen. Die Instance-Größe ist `0x5C0`; beide Matrixpuffer liegen vollständig in dieser Instanz.

`sh tools/telepod/compile.sh` erzeugt das MIPS-Objekt. `ZIG` kann auf eine andere kompatible Zig-Installation zeigen. Das eingefrorene Modell liegt in `assets/Telepod`, daher ist Blender für einen normalen ROM-Build nicht nötig.

`bake.py` wird über Blender aufgerufen und erhält als letzte drei Argumente die gelieferte `telepod6.blend`, die Brundle-DAE und einen Ausgabeordner. Die DAE wird explizit samt UV-Daten importiert. Das Scan-Bild wird neben der DAE mit gleicher Basis und `.jpg` erwartet. Das Foto muß für den ROM-Build zusätzlich als `fly.jpg` im Assetordner liegen. Das Skript führt keine eingebetteten Quellskripte aus.

`mesh.convert(..., shared_joints=False)` verhindert beim mechanischen Modell, daß deckungsgleiche Punkte unterschiedlicher beweglicher Teile miteinander verschweißt werden. Der bisherige Doctor verwendet unverändert die gemeinsame Joint-Zuordnung.

`room.py` filtert lokale Möbel-Dreiecke im östlichen Wandbereich, erhält strukturelle Boden-/Wand-/Deckenflächen und verwendet denselben Bereich für die Kollision. Die Actorlisten bleiben mit allen alten Einträgen erhalten; nur der Telepod kommt hinzu. Das Hinterzimmer wird nicht geändert.

`python3 tools/telepod/test.py BASE_ROM BUILD_DIRECTORY` prüft die tatsächlichen ROM-Daten und führt den kompilierten MIPS-Code mit Unicorn aus. `export.py` erzeugt und prüft Update und kumulativen BPS-Patch.

`preview.c` steuert den Emulator über Controller-Eingaben. Nach dem Öffnen läuft Link wieder durch den freien Gang. Tageszeit, Gestalt und Anfangseinstieg sind gesetzte Testbedingungen. Kamera und Figurenpositionen werden während der Aufnahme nicht überschrieben. `MM_PREVIEW_SEED` bezeichnet den lokalen Emulator-Testspielstand. Die Libretro-/EGL-Aufnahme entspricht den bisherigen Doctor-Aufnahmen.

Zustand: ActorContext.sceneFlags.switches[1], Bit 31, ist Schalter 63 der Laden-Szene. Er wird erst nach Ende des Fallens gesetzt. Der normale Zyklusmechanismus speichert ihn beim Szenenwechsel und löscht ihn beim Zeitreset. Es wird kein zusätzlicher globaler Save-Bereich belegt.


## Aktuelle Modellkonstruktion

`python3 tools/telepod/model_n64.py ASSET_DIRECTORY` erzeugt die aktuelle `pod.json` ohne Blender oder Originalarchiv. Sie ersetzt ausschließlich die automatisch reduzierte Kapsel. Die ringförmige Hülle, Rippen, Haube und Tür bestehen aus gleichmäßigen Umfangssegmenten. An der oberen Naht nutzen alle Teile dasselbe 36er-Raster, einschließlich des festen Türsturzes. Der Radius wird über das gemeinsame Höhenprofil bestimmt. Die Tür öffnet 112 Grad um ein seitliches Scharnier.

`model_blender.py` erzeugt aus dieser Geometrie eine editierbare `telepod-n64.blend`, mit gesonderten mechanischen Teilen und einer keyframe-animierten Tür. Der alte `bake.py` beschreibt weiterhin die Herkunft der Fliege und den vorherigen, automatisch reduzierten Prototyp; er erzeugt nicht die aktuelle Kapsel.

`test_model_n64.py PREVIOUS_BUILD NEW_BUILD ASSETS` prüft die gemeinsame obere Naht an der tatsächlichen N64-Rundung und vergleicht den kompilierten Interaktionscode, alle Fliegenmatrizen sowie Raum-/Kollisionsänderungen mit dem ausgelieferten Vorgänger.

`export.py DOCTOR_CORRECTION3 NEW_ROM PREVIOUS_TELEPOD_ROM` erzeugt zusätzlich das kleine N64-Korrekturupdate für die erste Telepod-Fassung. Die bisherigen stabilen Komplett- und Doctor-Updatepfade werden auf die neue Fassung aktualisiert. Der dritte optionale Parameter von `package.py` bestimmt den Namen der versionierten MP4-ZIP.
