# Spinnen, Jabu und korrigierte Musik

Aktueller kumulativer Patch: **Spinnen-Jabu-Musik-V10-PAL11.bps**. Auf eine saubere europäische Majora’s-Mask-ROM, Revision1/PAL1.1 anwenden. Quell-SHA256: `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Die vollständige ROM bleibt lokal.

## Spinnen

- Granny verwendet jetzt die tatsächliche Y-Hochachse ihres gelieferten Modells und steht nicht mehr senkrecht. Anacondas Vorwärtsrichtung ist ebenfalls normalisiert. Die vorhandenen Laufanimationen der drei Küstenmodelle bleiben Grundlage.
- Schnelle, kurze Vorstöße mit Richtungswechseln und begrenzter Verfolgung:3,1 bzw.4,3 Spieleinheiten pro Update, dazwischen kurze Pausen. Wege bleiben innerhalb des jeweiligen Bereichs; native Wand-/Bodenprüfung verhindert, dass der Körper durch Hindernisse oder über große Höhenkanten weiterläuft.
- Die Küstenspinnen erscheinen als Deckenspinnen: erst ein langsameres Abseilen am sichtbaren Faden, dann der schnellere Schluss der Abwärtsbewegung und das Krabbeln am Boden. Das Modell bleibt dabei waagerecht. Native Skulltula-Geräusche für Erscheinen, Aufsetzen, kurze Laufvorstöße und Tod; keine weiterlaufende Tonschleife nach dem Tod.
- Die Sumpfspinne verwendet das ursprüngliche gelieferte Modell und dessen55-Knochen-Rig. Ein neuer alternierender Achtbein-IK-Laufzyklus ersetzt die ungeeignete globale Demonstrationsbewegung. Beine und Körper bewegen sich gemeinsam; es wird nicht nur ein statischer Körper verschoben.24 Posen und gemeinsam genutzte Matrizen sparen gegenüber der alten51-Posen-Fassung Speicher.
- Küstenspinnen sind nun in der passenden Gegnerliste für das normale Anvisieren. Sie lösen keine zusätzliche Kampfmusik aus. Die Sumpfspinne bleibt von Laytons NPC-Funktionen getrennt behandelt.
- Alle acht ursprünglichen Küsten-Tokenflags und insgesamt30 Tokens bleiben erhalten. Jede Küstengroßspinne zählt eins; die Sumpfspinne setzt dieselben fünf ursprünglichen Flags und zählt fünf. Treffer kommen vom normalen Bogen-/Kollisionssystem.

## Jabus Mund und Rachen

Die erste Rachenöffnung passt jetzt genau an die ursprünglichen Mundkanten bei z430: Bodenhöhe−200 statt−220, Bodenbreite120, maximale Breite160 und Höhe160. Das beseitigt die20-Einheiten-Stufe und die unpassenden Eckpunkte. Die mittlere Rutschspur und der begehbare Rückweg am Rand bleiben erhalten.

Die ursprünglichen Mundtexturen/Paletten werden aus dem Mund-Referenzraum übernommen und lokal adressiert. Sie zeigen nicht mehr versehentlich auf Texturdaten an denselben Adressen der OoT-Szene. Fleischfarben erhalten einen etwas dunkleren Weinrotton; neutrale Zahnfarben bleiben erhalten. Der alte schwarze Abschlussfade ist an der jetzt offenen Verbindung aufgehellt. Der Einstieg blickt mit korrekt gepackten180Grad in den Rachen; die Kamera verwendet die native nahe Dungeon-Einstellung.

Kammer und wabernde Wände bleiben der Original-Bumerangraum aus der gelieferten OoT-ROM. Raab, Squid, Skelett, Knochen und die bestehenden Tages-/Dialogregeln bleiben erhalten. Die vier Propmodelle wurden anhand ihrer abgeflachten Displaylisten/Vertex-/Texturdaten gegen V8 identisch geprüft.

Das originale Jabu-Thema (OoT-Sequenz0x26) ist als native MM-Sequenz umgesetzt: originale Noten, Tempo76, Dynamikkurven, fünf Kanäle und3072-Tick-Loop. MM-Flöte, Marimba, Streicher und dezentes MM-Schlagzeug geben ihm die neue Besetzung. Sequenzpegel62; keine zusätzliche MP3-Lautheitsanhebung. Die Datei benötigt nur2466 Sequenzbytes und vorhandene MM-Fonts3/32.

Die neue Musikbelegung gilt ausschließlich in diesem Raum. Der Raumakteur sichert den bisherigen Sequenz-/Fontverweis beim Laden und stellt ihn beim Verlassen wieder her. Die ursprüngliche ROM-Tabelle bleibt unverändert; die Wiederherstellung wurde nach dem Raumwechsel nativ geprüft. Andere Szenen behalten ihre bisherige Musik.

## Aufnahmen

Alle MP4s: native Mupen64Plus-Next-Ausgabe mit normaler Spielkamera,960×720,50fps,H.264/AAC und echtem Spielmix. Kein zusätzliches Audio-Mastering. Die Einzelbegegnungen verwenden vorbereitete Test-Spielstände mit Bogen und Startposition vor der jeweiligen Spinne. Innerhalb der Clips laufen Bewegung, Kamera, Anvisieren, Bogentreffer und Tokenvergabe über echte Controller-Eingaben. Keine gesetzten Trefferflags, keine direkten Kameraschreibzugriffe und keine nachträglich animierten Modelle.

`Kueste-Spinnen-Abseilen-und-Krabbeln-720p.mp4` verbindet drei **separate Begegnungen** mit Granny, Anaconda und der schwarzen Spinne. Die Einzelclips liegen ebenfalls hier. `Sumpf-Schneller-Lauf-720p.mp4` zeigt den schnellen Lauf und die Fünf-Token-Belohnung. Es handelt sich nicht um einen durchgehenden Questdurchlauf.

`Jabu-Mund-Rachen-MM-Musik-720p.mp4` beginnt mit einem Test-Spielstand bereits im Mund bei(0,−200,650). Der Weg durch die Verbindung, die Rutsche und der Rückweg werden ohne Sprung innerhalb der Aufnahme gespielt. Danach testet ein separater Raumwechsel außerhalb der Aufnahme die Wiederherstellung des bisherigen Musikverweises.

`native-tests.json` enthält Treffer-/Tokenprüfung, Audiomaxima und freien Speicher der Aufnahmen. `validation.json` dokumentiert den vollständig angewendeten und byteweise mit dem getesteten Build verglichenen Patch. Alle übrigen1574 verglichenen DMA-Dateien, Original-Soundfonts, Labormusik, B/B2 und Guide-Seiten oberhalb64MiB bleiben identisch zu V8. Die ROM bleibt128MiB groß; keine weitere Vergrößerung. Messwerte gelten für die getesteten Begegnungen.

## Quellen und Reproduktion

Die tatsächlich korrigierte Spider-Dance-Musik liegt unter [V10](../Spider-Dance-MM-V10/README.md); V9 wurde verworfen. `tools/layton/spider_music_v10.py` reproduziert die Musik bytegenau aus V8 und der gelieferten Orchester-MIDI. Die MM-Instrumentnummern sind in dieser Fassung anhand der tatsächlichen Instrumentfamilien korrigiert.

Neue/aktualisierte Werkzeuge:

- `tools/coast-spiders/{bake.py,actor.c,movement.h,refresh.py}`: Koordinaten, schnelle Bewegung, Faden und Aktualisierung vorhandener Overlays ohne doppelte alte Modellblöcke.
- `tools/layton/{spider_gait.py,spider.py,actor.c}`: ursprüngliches Rig, neuer IK-Gang und native Umsetzung.
- `tools/jabu-stomach/{mouth.py,original_room.py,actor.c,refine.py,revoice_music.py}`: passende Verbindung, Textur-/Farbkorrektur, Raum-Musik und Übernahme in den bestehenden Projektstand.
- `tools/native-preview/`: verwendete Controller-Aufnahmen, EGL-Helfer und Test-Startpositionen. Die Positionsänderungen der Aufnahme-ROMs werden nicht in den Produktionspatch übernommen.

Die Eingaben sind die weiterhin lokalen, vom Nutzer gelieferten Modelle/ROMs und die bereits exportierten Mesh-/Rigdateien. Es werden keine neu erfundenen Charaktermodelle verwendet. Animation und Faden sind auf den vorhandenen Modellen bzw. als einfache native Geometrie implementiert.
