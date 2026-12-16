# Die Vogelspinne in der Termina-Ebene

[Gesamtpatch für PAL Revision 1](../Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps) · [Kampf als MP4](Termina-Spinne-Finale-720p.mp4) · [Siegesjingle als MP3](Level-Completed-MM-V3.mp3) · [Vergleich V2 und V3](Level-Completed-V2-V3.mp3)

Den BPS einmal auf das unveränderte europäische Original in Revision 1 anwenden. Alle bisherigen Änderungen sind enthalten. Die [Prüfsummen](preservation.json) beziehen sich auf die entpackte Z64-Datei. Das [Tenna-Paket](../Tenna/README.md) bleibt separat.

![Die Spinne löst sich im Spiel auf](Todesflammen.png)

[Bild vom Wandabstieg](Wandabstieg.png)

## Neuer Durchlauf

| Zeit | Ereignis |
|---|---|
| 4,3 s | Wandabstieg und Beginn der Bossmusik V9 |
| 19,7 s und 36,7 s | Die Spinne zieht sich zurück, Link folgt ihr |
| 50,6 s | Letzter Treffer und Beginn der Sterbeanimation |
| 54,7 s | Siegesfanfare mit dem Thema „Level Completed“ |
| 61,2 s | Link erhält den Herzcontainer |

Die Aufnahme stammt aus Mupen64Plus Next mit GLideN64. Das Spiel läuft mit der normalen Kamera im 4:3-Format. Die MP4 zeigt einen durchgehenden Versuch vom Anlauf bis zur Belohnung. Nur der Start vor der Spielersteuerung wurde entfernt. Der Ton stammt vollständig aus diesem Durchlauf. Für die AAC-Kodierung wurde der Pegel gleichmäßig um 2 dB abgesenkt.

Der private Teststart setzt Link vor die Mauer, mit 16 Herzen, Kokiri-Schwert, Schild, doppelter Abwehr und dem Begegnungszähler vor dem garantierten Auftreten. Das [Startprotokoll](start.json) bestätigt den Abgleich von Laufzeitcode, Modellen und Audio. Danach steuert ein Skript Link per Controller. Es wertet unter anderem Entfernung und Angriffsphase aus. Im Kampf wurden weder Lebenspunkte noch Schadenswerte oder Gegnerzustände geschrieben. Link landet 24 Treffer, nutzt den Schild, weicht aus und verfolgt die Spinne zweimal. Seine maximale Energie steigt von 16 auf 17 Herzen.

Die [frühere Aufnahme mit V6](../Termina-Spinne/Termina-Spinne-Kampf-720p.mp4) bleibt im Archiv. Die Bilder Gegenangriff und Aufloesung-Test stammen aus dem ersten Testdurchlauf. Die Bilder auf dieser Seite stammen aus dem veröffentlichten Durchlauf.

## Ton und Spielverhalten

Die Bossmusik V9 ist in beiden Kanälen bytegleich erhalten. Die Fanfare übernimmt alle 114 Noteneinsätze der sechs DS-Stimmen mit 100 BPM. Die Instrumente stammen aus der PAL-ROM von Majora’s Mask. Die Arpeggien liegen links und rechts, die Oberstimmen der Akkorde sind betont, und der Bass erhält weniger Hall als die Begleitung. Die native Fanfare spielt einmal. Erst nach ihrem Ausklang lässt sich der Container aufnehmen.

Der [MP3-Vergleich](Level-Completed-V2-V3.mp3) spielt V2 und anschließend V3 bei jeweils −18,78 LUFS. Die Einzel-MP3 ist eine Hörfassung. Der [Spieltontest](Kampf-Nativ.json) vergleicht acht Ausschnitte der Fanfare mit dem aus der MP4 dekodierten Ton. Der [MIPS-Test](progress-tests.json) prüft unter anderem die Freigabe der Modellpuffer, das einmalige Einsammeln und alle 256 Eingabewerte für die Speichermaske beim Zeitreset. Die [Bauanleitung](../../tools/ultimate-spider/README.md) beschreibt den Ablauf.

Ein [separater Emulatortest](Wiedereintritt.json) beginnt nach dem Sieg mit einem noch nicht eingesammelten Herzcontainer. Nach der Aufnahme und einem erneuten Feldwechsel bleiben Spinne und Belohnung verschwunden.

![Link erhält den Herzcontainer](Herzcontainer.png)
