# Jabu: drei Magenkammern und Bull Worm

Kumulativer BPS-Patch für **Majora’s Mask Europa, Revision 1 (PAL 1.1)**. Auf die saubere ROM anwenden, nicht auf einen bereits gepatchten Build. Keine vollständige ROM enthalten.

## Spiel

- Drei kompaktere Kammern auf Grundlage des bereits übernommenen originalen OoT-Bumerangraums. Die Kammern werden einzeln über native transparente Raumübergänge geladen. Ein schmaler Gang verbindet ihre Eingänge. Körperbreite und -tiefe betragen 72 % der vorherigen Fassung; die Verbindung ist nur 64 Einheiten hoch. Der kleine Link kann hindurch. Als Zora vor der Engstelle die Maske abnehmen.
- Jabus ursprünglicher Mund, seine Verbindung zum Inneren und der Rückweg bleiben vorhanden. Der Boden des Verbindungsgangs fällt zu den weiteren Kammern leicht ab. Die Geometrie pulsiert nur noch sanft.
- Tag 1: Raab und der getrocknete Tintenfisch in Kammer 1. Tag 2: das bisherige Skelett in Kammer 2. Tag 3: die bisherigen Knochen in Kammer 3. Die vorhandenen Raab- und Skelettmodelle werden weiterverwendet.
- Der gelieferte MySims-Fernseher steht in Kammer 1; Woody liegt in Kammer 2. Vader bleibt auf Wunsch vorerst außerhalb des Spiels; seine Vorlage ist für später gesichert. Der Fernseher hat eine feste Kollision. Tajas Kommentare lassen sich mit Z-Anvisieren und C-oben abrufen. Wortlaut:
  - „Hey, das ist doch ein 1A Fernseher, den kann man bestimmt noch benutzen, komm pack mit an.“
  - „Gruselig, der sieht ja schon fast lebendig aus.“
- Die Sumpfspinne verwendet 36 verbundene Wegpunkte auf dem oberen Laufgang, folgt Link über dessen Ecken und patrouilliert bei größerem Abstand. Die enge Begrenzung auf ihre Startposition ist entfernt. Ihr Lauftempo beträgt bis zu 4,2 Welteinheiten pro Update. Sie bleibt mit dem Bogen besiegbar und zählt weiter fünf Tokens.

## Musik

`SEQ_Bull_Worm_level_theme` wurde aus der gelieferten europäischen DS-ROM extrahiert: **neun Stimmen, 1.385 Noten, 90 BPM, 3.840 Ticks bei 48 PPQN**. Das Original-MIDI bewahrt Noten, Timing, Controller und originale Bank-Programmnummern. Für seine externen Originalklänge liegt die extrahierte SoundFont bei. Nitro-LFO-Befehle stehen als zeitgestempelte Text-Metadaten im MIDI; deren genaue DS-Wirkung wird von gewöhnlichen MIDI-Spielern nicht nachgebildet. Die SF2-Hüllkurven sind vereinfacht.

Im Spiel läuft die vollständige Notenfassung mit vorhandenen MM-Klängen als endloser Loop. Melodie, Bass und Begleitung behalten ihre Noten; die beiden Schlagzeugstimmen sind auf passende native MM-Drums umgesetzt. Keine zusätzlichen Noten. `Bull-Worm-MM-Spielpegel.mp3` stammt aus der nativen Spiel-Audioengine, ohne zusätzliche Verstärkung. `Bull-Worm-Original-DS-Vorschau.mp3` ist ein externer SoundFont-Vergleich, keine Spielaufnahme. Der MP3-Ausklang verändert den eingebauten Loop nicht.

Der private Musikverweis gilt für alle drei Kammern und wird beim Verlassen wiederhergestellt. Spider Dance V10, Brundles Musik, ursprüngliche MM-Samples und globale Fontzuordnungen bleiben unverändert.

## Downloads und Aufnahmen

- [Kumulativer BPS-Patch](Jabu-Drei-Maegen-PAL11.bps)
- [Tag 1 – 720p MP4](Jabu-Tag-1-720p.mp4): beginnt am normalen Spawn im Mund, führt durch alle Kammern und wieder hinaus.
- [Tag 2 – 720p MP4](Jabu-Tag-2-720p.mp4) / [Tag 3 – 720p MP4](Jabu-Tag-3-720p.mp4): beginnen mit Testspielständen an der ersten Verzweigung; Tageszustand vor Aufnahme eingestellt.
- [Sumpfspinne: Verfolgung – 720p MP4](Sumpfspinne-Verfolgung-720p.mp4): beginnt mit Testspielstand im oberen Raum.
- [Bull Worm – Spiel-MP3](Bull-Worm-MM-Spielpegel.mp3)
- [Original-MIDI](Bull-Worm-Original.mid) und [Original-SoundFont](Bull-Worm-Original.sf2)

Die MP4s zeigen echte Emulatorbilder mit unverändertem Spielton, 960 × 720, 50 Ausgabebilder/s und normalem Tempo. Während der Aufnahme erfolgen Bewegungen und Interaktionen ausschließlich durch Controller-Eingaben. Keine gesetzten Kamerapositionen, erzwungenen Treffer oder Positionssprünge innerhalb der Rundgänge. Zusätzliche Detailfotos verwenden separate Testspielstände und die normale C-oben-Egoansicht.

## Prüfung und Fortsetzung

Alle drei Kammern und Rückwege mit jeder Tagesvariante geprüft, beide Taja-Hinweise geöffnet und geschlossen, private Musikzuordnung nach dem Ausgang zurückgesetzt. In den menschlichen Link-Rundgängen mindestens **949.888 Byte** freier Arbeitsspeicher, keine fehlgeschlagenen Reservierungen. Die native Bogenprüfung ergibt fünf Tokens mit den ursprünglichen Flags `0x21600001`. Die Spinne legt bei der Verfolgung mehr als 400 Einheiten in X und 300 in Z zurück.

Der kumulative Patch wurde vollständig auf die saubere PAL-1.1-ROM angewendet und byteweise mit dem getesteten Build verglichen. ROM-Größe bleibt 128 MiB. Alle 141 Guide-Seiten, der Player-Overlay, die Küstenspinnen und Spider Dance V10 sind bytegleich zum vorherigen Build. 1.574 verglichene DMA-Dateien sind unverändert. Details: [validation.json](validation.json), [native-tests.json](native-tests.json), [Audioanalyse](audio-audit.json).

Buildquellen liegen unter `tools/jabu-stomach`, die Sumpfnavigation unter `tools/coast-spiders`. Die neuen vorbereiteten Props und die Navigation sind mitgesichert. Im Cloud-Workspace liegen der getestete Build und sämtliche Zwischenquellen unter `/workspace/shared/builds/Jabu-Drei-Maegen/`; bestehende lokale Projektarbeit wurde nicht zurückgesetzt. Siehe `tools/jabu-stomach/THREE_BUILD.md` für die Build-Reihenfolge.
