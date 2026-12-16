# Tenna – vorbereitete Figur und Thema

Tenna ist für den späteren Einbau vorbereitet: Originalrig mit 18 gewichteten Knochen, Idle-/Walk-/Talk-Animationen, Blender/GLB und ein kompiliertes natives PAL11-NPC-Overlay. Ein privater Emulatortest hat alle drei Aktionen, Bodenkontakt, Beleuchtung und den Speicher geprüft. Der aktive Gesamtbuild wurde dabei nicht geändert. Standort und Dialog sind offen.

- [Vorbereitetes Paket](Tenna-Bereit.zip)
- [MM-Musik V3 als MP3, zwei Durchläufe](Tenna-MM.mp3)
- [V2 und V3 nacheinander bei gleicher Lautheit](Tenna-V2-V3.mp3)
- [Becken einzeln hören](Tenna-Becken-V3.mp3)
- [Animationsvorschau im Studio, 720p](Tenna-Animationen-720p.mp4)
- [Modell im privaten Emulatortest, normale Spielkamera, 720p](Tenna-Emulatortest-720p.mp4)
- [Großes Modellbild](Tenna-Vorschau.png)
- [Emulatorbild](Tenna-Im-Spiel.png)

Das Thema ist eine überarbeitete MM-Besetzung von „MIKE, the BOARD, please!“ auf Basis der bereitgestellten MIDI. Alle zehn Parts und 1.048 Noten sind enthalten, das Tempo bleibt bei 190 BPM. Die MP3 ist eine externe Hörfassung. Die native VADPCM-Datei ist für die spätere Musikzuweisung vorbereitet; im Emulatorvideo läuft die bestehende Sumpfmusik. Die Testposition ist kein regulärer Tenna-Standort.

Bauwerkzeuge und Quellarchiv: [tools/tenna](../../tools/tenna/README.md). Der Gesamtpatch enthält weiterhin den bereits freigegebenen Spielstand mit der Spinnen-Bossmusik V9.

V2 ergänzt die in V1 fehlenden 40 elektrischen Snare-Schläge auf MIDI-Note 40. Die Instrumentenbesetzung bleibt erhalten, mit zusätzlichen Spielakzenten, vier Phrasenbögen und stärker getrennter Raumstaffelung. Die vollständige Fassung ist auf die integrierte Lautheit von V1 abgeglichen (−10,86 / −10,88 LUFS). [Direkter Vergleich: erst V1, dann V2](Tenna-V1-V2-Vergleich.mp3), jeweils die ersten 16 Sekunden bei gleicher Lautheit.

## Becken in V3

In V2 hatten beide Hi-Hats dieselbe Wellenform und Tonhöhe. Der Crash verwendete einen kurzen Schlag, bei dem bereits nach 82 ms 99 % der Energie abgeklungen waren. Für V3 wurden die Instrumente aus der PAL-ROM dekodiert und mit ihrer jeweiligen Stimmung gemessen.

| MIDI | Funktion | MM-Programm | Schläge | Ausklang in V3 |
|---|---|---|---|---|
| 42 | Geschlossene Hi-Hat | 32:151 | 72 | 71 oder 94 ms je nach Betonung |
| 46 | Offene Hi-Hat | 32:144 | 4 | 313 ms, schließt unmittelbar vor dem nächsten Anschlag |
| 49 | Crash | 32:164 | 4 | 1,096 s, klingt unabhängig von der Hi-Hat aus |

Im [Vergleich](Tenna-V2-V3.mp3) ist jeweils ein vollständiger Durchlauf zu hören. V3 beginnt nach 33,24 Sekunden. Auf beiden Seiten beträgt die integrierte Lautheit −14,18 LUFS. In der Einzelversion hört man die erste offene Hi-Hat bei 4,42 s und den ersten Crash bei 9,68 s. Alle 40 elektrischen Snare-Schläge bleiben erhalten. Die gemessenen Einsatzzeiten und Ausklänge stehen im [Prüfbericht](V3-Becken.json).

Das aktualisierte Paket enthält die vorbereiteten Modelldaten, das unveränderte Overlay, die V3-Audiodaten und Hörproben. Die frühere Testposition bleibt ausschließlich ein Modelltest.
