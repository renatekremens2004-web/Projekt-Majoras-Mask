**Historischer Stand. Die Instrumentbezeichnungen dieser Fassung waren teilweise falsch; korrigierte tatsächliche MM-Instrumente und aktuelle Musik: [V10](../Spider-Dance-MM-V10/README.md). V9 wurde vom Nutzer abgelehnt.**

# Spider Dance V8 und Spinnenaufnahmen

Der Abschnitt **2:00 bis zum Ende (3:21)** der ursprünglichen Orchester-MIDI wurde neu besetzt und gemischt. Hauptmelodie (Quellspur 29) mit originalen MM-Streichern; ursprüngliche Bassstimmen 28/31/33 und Gegenstimme 30 wieder durchgehend berücksichtigt. Hohe Flöten-/Glockenfiguren eine Oktave tiefer, dichte Begleitfiguren unter der Melodie zurückgenommen; kurze MM-Hi-Hats statt wiederholtem Crash-Teppich, einzelne Schlussakzente. Phrasen haben unterschiedliche Pegel und einen Anstieg zum Schluss. Keine neu komponierte Melodie.

Die 5372 Noten vor 2:00 wurden mit V7 inklusive Tonhöhe, Länge, Anschlag, Instrument, Lautstärke, Panorama, Hall und Bank verglichen und bleiben musikalisch identisch. **Der gesamte Sequenzpegel wurde von 90 auf 72 gesenkt.** Das ergibt in den unveränderten guten Passagen der nativen Engine etwa 3,8 dB weniger Musiklautstärke. Die MP3 hat **0 dB zusätzlichen Exportgain**, also den tatsächlichen Spielpegel. Die bisherigen MP3s hatten zusätzlich +3 dB Exportgain; deshalb ist V8 beim Vergleich entsprechend leiser. Das ist die gewünschte Lautstärkeanpassung und keine separate Normalisierung der einzelnen Abschnitte.

- `Spider-Dance-MM-V8-Spielpegel.mp3`: vollständiger nativer MM-Audiorender, 3:21, 320 kbit/s.
- `Spider-Dance-V8-ab-2m00.mp3`: direkt der überarbeitete Schluss, 1:21.
- MIDI, natives MML/ASEQ und Messberichte liegen daneben. MIDI-Programme 0/1 des Basskanals werden im nativen MML zu 129 (Dreieck) bzw. 130 (Sinus) aufgelöst. Die MIDI benötigt die zugehörigen MM-Klänge; ein GM-Player klingt anders.

## Native Spielaufnahmen in 720p

960×720, 50 fps, native Mupen64Plus-Next-Ausgabe, H.264/AAC mit tatsächlichem Spielmix, ohne nachträglichen Lautstärkeboost. Alle Spinnen sind frei sichtbar, ohne Zaun zwischen Kamera und Gegner. Bewegung, Anvisieren, Bogentreffer und Tokenvergabe laufen über die implementierten Spielmechaniken. Alle vier Gegner wurden mit normalen Controller-Bogeneingaben getötet; keine erzwungenen Kollisionstreffer und keine Kamera-Schreibzugriffe.

`Kueste-Alle-Neuen-Spinnen-720p.mp4` ist eine **Montage dreier separater Begegnungen**: Granny, Anaconda, schwarze Spinne. Die Einzelclips sind zusätzlich verfügbar. `Sumpf-Riesenspinne-720p.mp4` zeigt die Sumpfspinne einschließlich fünf Tokens. Die Test-Spielstände starten direkt vor den Gegnern; die Raum-Startpositionen wurden ausschließlich für die Aufnahmen gesetzt. Dies ist kein ungeschnittener Weg durch die gesamte Quest. Die veröffentlichten Produktionsdaten enthalten diese Test-Startpositionen nicht.

Im Küstenhaus zählt jede große Spinne ein Token; insgesamt bleiben 30 Tokens. Die Sumpfspinne zählt fünf. In den aufgenommenen Spielmixen inklusive Pfeil-, Treffer- und Belohnungsgeräuschen wurden keine übersteuerten PCM-Samples gemessen. Niedrigster beobachteter freier Speicher: Küste 1.037.648 Bytes, Sumpf 922.512 Bytes; keine fehlgeschlagenen Testframes. Das sind Messwerte dieser Begegnungen, kein Nachweis für jede denkbare Spielsituation.

## Einbau und Erhaltung des bisherigen Projekts

`Kueste-Spinnenhaus-Musik-V8-PAL11.bps` ist kumulativ und wird auf eine saubere europäische Majora’s-Mask-ROM, Revision 1 / PAL 1.1 angewendet. Erwartete SHA256: `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Keine Voll-ROM wird veröffentlicht. Der Patch wurde vollständig angewendet und mit dem getesteten Produktionsbuild byteweise verglichen.

Gegen V7 wurden alle übrigen belegten DMA-Dateien byteweise geprüft. Nur DMA-Tabelle (2), Sequenzzeiger im Core (49) und Sequenzdatei (1585) ändern sich. Alle Original-Samplebanken, Instrumenttabellen, andere Musik, Räume, Modelle, Questprogramme und der Guide-Bereich oberhalb 64 MiB bleiben identisch. Die ROM-Größe bleibt 128 MiB; dieser Umfang bestand bereits wegen des Guides. B, B2 und bisherige Musikfassungen bleiben erhalten.

Reproduktion, mit den bereits eingerichteten Python-Abhängigkeiten und SEQ64:

```sh
python tools/layton/spider_music_v8.py V7.mid original-orchestra.mid current-v7.z64 output --seq64 /path/to/seq64_console
```

`test.z64` ist der Produktionsbuild. `audition.z64` ist ausschließlich zum separaten Musikexport gedacht und schaltet andere Sequenzen/Soundeffekte ab; es wird nicht als Spielbuild ausgeliefert.
