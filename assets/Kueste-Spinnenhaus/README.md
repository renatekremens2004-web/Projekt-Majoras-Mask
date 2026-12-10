Aktueller Stand V4: Spinnen15 und16 stehen frei im Speiseraum. Dort sind nun maximal drei Instanzen geladen; gemessen mindestens1037648Byte Heap frei. Musik und neue Messungen siehe media/Spider-Dance-MM-V4. Die folgende V3-Beschreibung dient als ursprüngliche Dokumentation.

# Schädelküsten-Spinnenhaus / Spider Dance V3

Acht der dreißig ursprünglichen Token werden von großen Spinnen vergeben: vier Granny-Spinnen, drei Anaconda-Spinnen und eine schwarze Spinne. Alle verwenden die gelieferten Modelle und deren originale Laufanimationen. Das vierte, weniger gruselige Walk-Cycle-Modell ist als Quelle archiviert.

Ersetzt werden die zwei Gold-Skulltulas aus Töpfen (11, 26), zwei aus Bildern (19, 20), drei am Kronleuchter (16–18) und die hoch an der Decke (15). Töpfe, Bilder und Kronleuchter bleiben als Einrichtung. Jede Ersatzspinne hat genau das ursprüngliche Treasure-Flag, erscheint bei Annäherung, fällt herunter, bewegt sich und ist mit Pfeilen oder Schwert tödlich treffbar. Kein neuer Speicherstand-Bereich und kein Token-Farming.

Die Räume, Übergänge, übrigen 22 Token und die ursprüngliche Belohnung bleiben erhalten. Positionen wurden auf Original-Kollisionsboden und Abstand zu Wänden/Regalen geprüft. Drei gemeinsam geladene Modelle statt acht Kopien: 96.960 Byte Overlay, 6.496 Byte je Instanz, höchstens zwei Instanzen pro Raum. In nativen Tests bleiben mindestens 1.040.592 Byte Heap frei, null fehlgeschlagene Zuweisungen. Keine Behauptung über echte N64-Hardware; geprüft in Mupen64Plus Next mit 8 MB RAM.

Die neue Spider-Dance-Fassung spielt wie bisher im Sumpf-Spinnenhaus. Ausgangspunkt ist die erste lange Orchester-MIDI, nicht die verworfene Synth-Fassung. Originale MM3-Instrumente, wiederhergestellte Bass-/Streicherstimmen, stärkere Balance in den beanstandeten Abschnitten und die originalen MM32-Drums. Der Rhythmus führt ein vorhandenes Quellmuster weiter. Keine neu komponierte Melodie. Höchstens 18 gleichzeitige Noten; native MP3-Aufnahme 3:21, 320 kbit/s, kein Clipping. Alle bisherigen MM32-Instrumente und 64 Drums behalten ihre ursprünglichen Sample-/Envelope-/Tuning-Werte.

Vorherige Quests einschließlich Layton, Guide, korrekt sitzendem Zylinder und Sumpf-Spinnen bleiben bytegleich. Brundle-Musik B/B2 und Laborstream bleiben unverändert. Siehe integrity.json und validation/native-results.json.

## Patch

Kueste-Spinnenhaus-und-Musik-V3-PAL11.bps wird direkt auf die saubere europäische MM Revision 1 (PAL 1.1) angewandt. Quell-SHA256: f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297. Der Patch enthält den kumulativen Projektstand und wurde vollständig zurück auf die Ziel-ROM angewandt und bytegleich geprüft. Die 128-MiB-ROM-Größe stammt vom vorhandenen 141-Seiten-Guide; durch diese Änderung kommt keine Vergrößerung hinzu. Ziel-SHA256 siehe integrity.json.

## Rebuild

Python benötigt mido, numpy und Pillow. Im Projektroot:

```sh
python tools/layton/spider_music_v3.py ORIGINAL_ORCHESTRAL.mid FITTED_HAT_BASELINE.z64 MUSIC_OUT --seq64 /path/to/seq64_console
python tools/coast-spiders/install.py MUSIC_OUT/test.z64 assets/Kueste-Spinnenhaus FINAL.z64
```

Die geprüfte Layton-Baseline hat SHA256 6e5d9e54ebdc717332395b4e709bda811d2463c5c89eda161d00e794ab26c464. actor.o und die gebackenen Originalanimationen sind mitgeliefert. Zum Neukompilieren wird der gleiche freestanding MIPS2/o32-Compiler wie tools/layton/compile.sh verwendet. source.py exportiert ein zuvor importiertes Originalmodell aus ROOT/LABEL/imported.blend (Blender-Argumente `-- ROOT LABEL`), bake.py erzeugt daraus die nativen Mesh-/Matrixdaten. Die drei Arbeitsbezeichnungen sind granny, anaconda und spider.
