> Neuer Stand: [runde Gänge, Bodenkorrektur und neue MM-Stimmen](../Jabu-Rund-MM-Stimmen/README.md).

# Jabu-Arbeitsstand: Raumanschlüsse und klarere MM-Musik

## Aktuelle Musik

[**Bull Worm – klarere Fassung als MP3, aus dem Spiel aufgenommen**](Bull-Worm-MM-Klar-Spielaufnahme.mp3)

Alle Klänge stammen aus der originalen MM-PAL-Samplebank, einschließlich Schlagzeug und Subbass. Die DS-Datei liefert die 1.385 Noten und ihre Einsätze und Längen. Der Mix erhält die zuvor verwendeten Klangfarben 11:1, 11:2 und 3:13; die frühere pauschale Bezeichnung von 11:0 als „Rock-Orgel“ war nicht belegt. Die gewünschte Orgelwirkung wurde nicht durch einen erfundenen neuen Notenpart ersetzt.

Die neue Mischung entfernt die zusätzliche Sättigung und die kurzen Ambience-Delays, reduziert den überdeckenden Subbass und schafft im Präsenzbereich Platz für die jeweils führende Stimme. Der Stream verwendet jetzt 32.000 statt 22.050 Samples pro Sekunde. Die MP3 ist eine native Spielaufnahme ohne nachträgliche Pegelanhebung: Spitze 16.338 von 32.767, RMS etwa 4.012. Sie ist etwas leiser als die verworfene dumpfere Fassung.

**Im Spiel läuft weiterhin ein gerenderter ADPCM-Loop, keine live abgespielte MIDI.** Der Musikstream belegt eine Stimme und streamt vom Cartridge-Speicher; die komplette Audiodatei wird nicht in den Spiel-Heap geladen. Es wurde keine DS-Instrumentenbank installiert und kein zusätzlich erzeugter Oszillator für diese Bull-Worm-Fassung verwendet.

Die letzte akzeptierte Labor-Synth-Hörprobe enthielt einen zusätzlich erzeugten Synth-Lead. Ihr Skript stellt den Lead im Bereich 900–3400 Hz gezielt vor die Begleitung und nimmt diese während seiner Einsätze leicht zurück. Diese Trennung war die Orientierung für den neuen Mix. Labor B, B2 und der akzeptierte Synth-Stand wurden nicht verändert.

## Magen und Aufnahme

[**Ununterbrochener Durchlauf durch Mund und alle drei Kammern, mit Rückweg – 720p MP4**](Jabu-Drei-Maegen-Korrektur-720p.mp4)

- Die Gangenden treffen die tatsächliche achteckige Öffnung des gelieferten OoT-Raums. Der hintere Anschluss bleibt bis hinter der Wand gleich breit und verengt sich erst danach.
- Die Ganghaut verwendet eine durchgehende UV-Abwicklung statt wechselnder Projektionen je Fläche. Die vormals unterschiedlich eingefärbten Hautstücke sind angeglichen. Der etwas andere Rotton des Mundes bleibt erhalten.
- Die originale Raumhaut ist neu aufgeteilt und an nah beieinanderliegenden Punkten verschweißt. Die zusätzliche äußere Kastenverkleidung ist entfernt.
- Auch die Rückwand pulsiert wieder. Acht gespeicherte Posen werden in sechs Zwischenstufen bei nativer Aktualisierung interpoliert. Drei wiederverwendete Vertexpuffer schützen noch laufende Grafikaufträge. Boden, Laufwege, Gegenstände und Anschlusskanten bleiben fest.
- Die Haut wird im Raum-Zeichenpfad gezeichnet. Der ursprüngliche Mund erhält explizit seinen benötigten Zweizyklus-Materialzustand zurück.
- Raab/Squid an Tag 1, Skelett in Kammer 2 an Tag 2, Knochen in Kammer 3 an Tag 3, Fernseher, Woody und ihre Taja-Hinweise bleiben erhalten. Vader bleibt zurückgestellt.

Der Film enthält native 960×720-Bilder mit Spielton bei normaler PAL-Geschwindigkeit, ohne Schnitte, Beschleunigung oder nachträglich eingesetzte Raumwechsel. Der Startspielstand wird vor der Aufnahme vorbereitet; danach bewegt sich Link mit normalen Controllereingaben. In der ersten Kammer steht Link kurz still, damit die Wandbewegung zu sehen ist.

**Noch offen:** An einzelnen Kamerawinkeln bleiben kleine schwarze Dreiecke am Bildrand sichtbar. In den engen Verbindungen kann die Kamera außerdem sehr nahe an die Wand kommen. Die Raumgrafik ist deshalb ausdrücklich noch kein vollständig bereinigter Abschluss. Die Aufnahme lässt diese Stellen sichtbar.

## Downloads und Nachweise

- [Kumulativer BPS-Patch für sauberes MM Europa Rev. 1](Jabu-Naehte-MM-Klar-PAL11.bps)
- [Mund und Rachen](Mund-Rachen-720p.png), [Kammer 1](Magen-1-720p.png), [Kammer 2](Magen-2-720p.png), [Kammer 3](Magen-3-720p.png)
- [ROM-/Patch-Prüfung](validation.json), [native Spieltests](Spieltests.json), [Bewegungsnachweis](Bewegung.json)
- [MM-Stimmen und Mix](arrangement.json), [native Audiopegel](audio-audit.json)

Der Patch ist auf der sauberen PAL-Rev.-1-ROM vollständig angewandt und mit der Test-ROM byteweise verglichen. Originale MM-Audiodaten, das Laborprogramm 16, Player/Guide und alle 141 Guide-Seiten sowie Spider Dance und die geprüften Spinnenkampf-Overlays bleiben erhalten. Der ursprüngliche Arbeitscheckout mit lokalen Änderungen wurde nicht zurückgesetzt. Frühere MP3s und Patches sind als Zwischenstände erhalten; aktuell ist nur die oben verlinkte klare Fassung.
