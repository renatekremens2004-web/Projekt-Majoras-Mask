# Bossmusik V5

[Komplette MP3](../Laboratory-Boss-MM-V5.mp3) · [Original → MM, bei gleicher Lautstärke](../Original-MM-V5-Lautstaerkevergleich.mp3)

Der Vergleich enthält zuerst den Anfang im Original und in MM, anschließend einen Ausschnitt aus der zweiten Hälfte im Original und in MM. Jeder Ausschnitt ist auf −16 LUFS angeglichen; die Gainwerte stehen in `comparison.json`.

Die vorherigen Fassungen setzten MIDI-Noten mit einer allgemeinen SoundFont-Artikulation um. V5 lässt stattdessen die originale SSEQ durch den vorhandenen Nitro-Treiber laufen. Nur die Wellenformen werden durch dekodierte MM-Samples ersetzt; die ursprünglichen Steuerdaten für Hüllkurven, Gates, Panning und die 16 Kanäle bleiben aktiv. Die metallische Gegenfigur erhält MM 26:3, die tiefe spätere Stimme MM 22:2, die unruhige frühe Fläche MM 21:12 in korrigierter Lage. Bass und Hauptschläge behalten die quellnahen MM-Klänge.

Alle 1.400 nativen Noteneinsätze einschließlich Zeitpunkt, Spur und Tonnummer sind gegen die Originalsequenz geprüft. Es gibt keine zusätzlich komponierten Noten. Das Master nutzt einen zweiten nativen Durchlauf, damit ausklingende Noten am Loopanfang vorhanden sind. Die RMS-Verhältnisse der acht Stimmen folgen dem Original; eine gemeinsame Peakbegrenzung hält den Master unter 0,85. Die Spielintegration bleibt der vorhandene Stereo-VADPCM-Stream. DS-Wellenformen sind darin nicht enthalten.
