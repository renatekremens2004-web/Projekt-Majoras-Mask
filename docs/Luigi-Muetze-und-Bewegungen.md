# Luigi-Mütze und flüssigere Bewegungen

Luigi (der frühere Gorman aus Unruhstadt) trägt die grüne Luigi-Mütze aus Super Mario 64 DS. Sie hängt am Kopfknochen und geht beim Drehen und Nicken mit. Die vorhandene Kopfbewegung und der Tagesablauf bleiben erhalten. Die Mütze ist ausschließlich am Actor En_Gm ergänzt; das gemeinsam verwendete Modell der Pferdezüchter wurde nicht verändert. Das zusätzliche Modell hat 76 Dreiecke und benötigt mit Textur und Zeichenroutine etwa 7,3 KiB im Actor-Overlay.

[Bild von vorne](../media/Luigi-Muetze-Vorne.png) · [Bild von der Seite](../media/Luigi-Muetze-Seite.png)

Die Bilder stammen aus der laufenden ROM in der Milchbar. Für die Nahansichten wurde die Testkamera auf Luigi gerichtet. Die Testkamera ist nicht Bestandteil des Patches. Für Luigi wird kein MP4 geliefert.

Beim Business-Fisch werden die übernommenen Posen jetzt zwischen den bisher gespeicherten Schritten interpoliert. Die bewegten Modellpunkte des Fischs und der drei Podracer werden mit sechzehnfacher Koordinatengenauigkeit berechnet und beim Zeichnen zurückskaliert. Kleine Bewegungen springen dadurch nicht mehr zwischen ganzen Welteinheiten. Die normale Bildrate des Spiels bleibt erhalten. Dies ergänzt die vorhandenen Bewegungen; es ist keine vollständige Übertragung aller Skelettanimationen aus den Originalspielen.

[Vier MP4-Spielaufnahmen in 1280×960 im ZIP](../media/Fluessige-Bewegungen-HD-MP4.zip)

Enthalten sind Business-Fisch, Aldar Beedo, Mawhonic und Gasgano. Alle Clips verwenden vorbereitete Teststände. Fisch und Mawhonic sind mit Spielkamera aufgenommen, Aldar und Gasgano mit einer festen Nahansicht der Testkamera. Die Geometrie wurde direkt mit GLideN64 in 1280×960 gerendert; die kleinen Originaltexturen bleiben unverändert.

## Patch auswählen

Nur eine passende Variante anwenden:

- [Update auf die letzte Business-Fisch-Version inklusive GLideN64-Fix](../patches/Luigi-Muetze-und-fluessige-Bewegungen-Update.bps). Eingabe-SHA-256: `148bab9e4f64da9ecda15e3194de37d0a8c1163ddfff57e00be144b03f41cf77`.
- [Komplettes Zusatzupdate auf die unveränderte Fortschritt-Debug-V2-ROM](../patches/Luigi-Muetze-und-fluessige-Bewegungen-DEBUG-V2.bps). Eingabe-SHA-256: `1df253b87991875470f061fe99ab56304454aa0e59c4c619fe1a1457be405ec3`. Enthält auch die bisherigen Podracer-Animationen und den Business-Fisch samt Notizbuchporträt und GLideN64-Fix.

Beide erzeugen dieselbe ROM mit SHA-256 `002242e67e6e6579d105931c3a8b1ca791ca23f2f76371a32acaeee95ce7c665`. Die Zusatzpatches passen nicht direkt auf die unveränderte Nintendo-ROM.

## Prüfung und Quellen

Beide BPS-Dateien wurden angewendet und bytegenau mit der Ziel-ROM verglichen. Die geänderten Nutzdateien sind die fünf Actor-Overlays und deren Einträge in der Actor-Tabelle. Räume, Textdateien, gemeinsam verwendete Objekte und Notizbuchdaten erhalten durch dieses Update keine neuen Änderungen.

Im Emulator geprüft: Luigis Mütze während seiner sitzenden Kopfbewegungen in der Milchbar, Fisch am Tresen im Gespräch und Handelsmenü, Aldar und Gasgano in ihrer Standbewegung sowie Mawhonics Gespräch und Gestik. Der Test lief mit Mupen64Plus-Next, GLideN64 und 8 MiB RDRAM. Luigis übrige Tagesabläufe und ein vollständiger Durchlauf aller Quests wurden für dieses kleine Update nicht erneut gespielt.

Die ergänzten C-Routinen und die verwendeten Einbauskripte sind unter `tools/luigi-bewegungen` archiviert. Die Skripte beziehen sich auf die Arbeitsdateien dieser Sitzung und sind kein eigenständiger Build ohne diese Quelldateien.
