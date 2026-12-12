# Kleine Pikmin im Dämmerwald-Tempel

Zwölf Pikmin aus dem gelieferten Archiv laufen in vier Räumen des Dämmerwald-Tempels: je ein roter, blauer und gelber Pikmin in Raum 0, 1, 3 und 9. Sie sind einschließlich Blatt acht Spieleinheiten hoch. Jeder wählt eigene kurze Zufallswege innerhalb seines geprüften Bereichs und macht Pausen. Sie sind friedliche Umgebungsfiguren und blockieren Link nicht.

Alle drei Modelle besitzen jetzt ein echtes Skelett mit acht Knochen und Gewichten für Körper, Kopf, Arme, Beine, Stiel und Blatt. Der 32-Frame-Gang bewegt Arme und Beine gegensinnig; Kopf, Stiel und Blatt schwingen mit. Die vorhandene Geometrie und die Originaltexturen bleiben erhalten. Falsch benannte bzw. falsch untergeordnete Teile im Upload wurden anhand ihrer tatsächlichen Position zugeordnet. Die editierbare Blender-Datei und die GLB enthalten drei Skins mit je acht Knochen und drei Laufanimationen.

## Downloads

- [Spielaufnahme, 720p mit echtem Spielton](Pikmin-Daemmerwald-720p.mp4): vier getrennte vorbereitete Raum-Teststände nacheinander, jeweils normale Spielkamera. Kein kompletter Tempeldurchlauf. Die Figuren bleiben absichtlich sehr klein; Beleuchtung und Sicht folgen dem Originalspiel.
- [Kumulativer BPS-Patch](Pikmin-Daemmerwald-PAL11.bps): auf die saubere europäische Rev.1-ROM anwenden.
- [Blender-Rig](../../assets/Pikmin/Pikmin-Rigged.blend) und [animiertes GLB](../../assets/Pikmin/Pikmin-Rigged.glb).
- `Rig-Vorschau.png` zeigt die Modelle im Asset-Renderer; `Raum-*-Spielbild.png` sind echte Spielbilder.

## Prüfung und Speicher

Alle zwölf Laufbereiche wurden auf durchgehenden Boden und Wandabstand geprüft. Zur Laufzeit werden Boden, Wasser und Wände mit der nativen MM-Kollision geprüft; unpassierbare Schritte werden verworfen. Die native Option 0x200 verhindert dabei, dass die sehr kleinen Figuren den Boden irrtümlich als Wand behandeln. Die Blickrichtung dreht in begrenzten Schritten zum Ziel.

In jedem der vier nativen Raumtests wurden alle drei Farben erkannt, tatsächliche Positionsänderungen und fortschreitende Animationsphasen gemessen. Keine Bodenabweichung über vier Einheiten, keine Arena-Fehler, keine Objektpufferüberschreitungen. Die minimale freie Arena lag bei 961.072 Byte. Ein gemeinsames Modell-/Animations-Overlay benötigt 76.192 Byte; jede Instanz 1.376 Byte, drei pro Raum. Keine neue Objektbank und keine frameweisen Heap-Allokationen. Während eines Raumwechsels können wie üblich die Figuren beider Räume kurz gleichzeitig geladen sein.

Der BPS wurde erneut angewendet und ergibt bytegenau das Ziel. Ausschließlich die neun Dateien in preservation.json ändern sich. Alle anderen logischen DMA-Dateien sind bytegleich mit dem Präsidenten-Zylinder-Build: frühere Masken, Uhri, Layton, Guide, Ingo, Brundle und Musik bleiben erhalten. Ein bisher deaktivierter DMA-Slot und ein freier Actor-Eintrag werden verwendet. Die Aufnahme-Startpositionen sind nur in separaten Test-ROMs verändert; der Release-Patch behält die normalen Eingänge.

## Neubau

`blender -b -P tools/pikmin/rig.py -- SOURCE_DIRECTORY RIG_DIRECTORY` liest das entpackte Originalarchiv und erzeugt Blender-Rig, GLB, Texturen, Pose-/Geometriedaten und Asset-Vorschau. Danach: `python tools/pikmin/build.py PRESIDENT_ROM RIG_DIRECTORY OUTPUT_DIRECTORY`. `check_placements.py ROM build.json RESULT.json` prüft die Laufbereiche. `fixtures.py ROM OUTPUT_DIRECTORY` erzeugt ausschließlich die vorbereiteten Aufnahme-Starts; `native_test.c` misst Bewegung, Animation und Speicher im nativen Emulator.
