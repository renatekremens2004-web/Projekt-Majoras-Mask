# Die Brut der Vogelspinne

[Vollständiger Kampf](Termina-Spinne-Finale-720p.mp4) · [Brutphase](Termina-Spinne-Brut-720p.mp4) · [Kampfende](Termina-Spinne-Schluss-720p.mp4) · [Gesamtpatch für PAL Revision 1](../Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps) · [Fanfare V4](Level-Completed-MM-V4.mp3)

Den BPS einmal auf das unveränderte europäische Original in Revision 1 anwenden. Alle bisherigen Änderungen sind enthalten. Die [Prüfsummen](preservation.json) beziehen sich auf die entpackte Z64-Datei. Das [Tenna-Paket](../Tenna/README.md) bleibt separat.

Die Vogelspinne in der Termina-Ebene hat jetzt 60 Lebenspunkte. Bei 36 oder weniger dreht sie Link den Hinterleib zu. Zunächst brechen 16 kleine schwarze Spinnen hervor. Wenig später schlüpfen acht weitere. Die Jungen stammen aus dem Modell und dem Laufzyklus der Mutter. Sie laufen auf beiden Seiten um Link herum und springen aus verschiedenen Richtungen auf ihn zu.

![Die erste Welle läuft auf Link zu](Brut.png)

Die Mutter ist während der Brutphase geschützt. Link kann die Jungen einzeln mit einem Treffer besiegen oder ihren Sprüngen ausweichen. Sind beide Gruppen erledigt, greift die Mutter sofort wieder an. Andernfalls graben sich die letzten Überlebenden nach etwa 18 Sekunden ein.

![Jungspinnen greifen aus mehreren Richtungen an](Sprung.png)

## Aufnahme mit Spielton

| Zeit | Ereignis |
|---|---|
| 4,27 s | Wandabstieg und Beginn der Bossmusik V9 |
| 19,66 s | Erster Rückzug der Mutter |
| 31,32 s | Die ersten Jungspinnen schlüpfen |
| 38,41 s | Die zweite Gruppe schlüpft |
| 48,63 s | Die Mutter stürzt wieder auf Link zu |
| 61,92 s | Zweiter Rückzug |
| 78,33 s | Letzter Treffer gegen die Mutter |
| 79,94 s | Siegesfanfare während der Auflösung |
| 82,06 s | Die Mutter ist verschwunden |
| 86,86 s | Link erhält den Herzcontainer |

In diesem Durchlauf waren bis zu 22 Junge gleichzeitig aktiv. Link hat 10 von ihnen besiegt. Die Kurzfassungen übernehmen Bild und Ton ohne erneute Kodierung aus dem vollständigen Film. Die Brutphase beginnt im Auszug mit einem kurzen Vorlauf ab 26,81 s, das Kampfende ab 74,36 s.

Die Aufnahme stammt aus Mupen64Plus Next mit GLideN64. Das Spiel läuft mit der normalen Kamera im 4:3-Format. Die MP4 zeigt einen durchgehenden Versuch vom Anlauf bis zur Belohnung. Nur der Start vor der Spielersteuerung wurde entfernt. Der Ton stammt vollständig aus diesem Durchlauf. Für die AAC-Kodierung wurde der Pegel gleichmäßig um 2 dB abgesenkt.

Der private Teststart setzt Link vor die Mauer, mit 16 Herzen, Kokiri-Schwert, Schild, doppelter Abwehr und dem Begegnungszähler vor dem garantierten Auftreten. Das [Startprotokoll](start.json) bestätigt den Abgleich von Laufzeitcode, Modellen und Audio. Danach steuert ein Skript Link per Controller. Es wertet unter anderem Entfernung und Angriffsphase aus. Im Kampf wurden weder Lebenspunkte noch Schadenswerte oder Gegnerzustände geschrieben. Link landet 30 Treffer gegen die Mutter, nutzt den Schild, weicht aus und verfolgt die Spinne zweimal. Seine maximale Energie steigt von 16 auf 17 Herzen.

[Wandabstieg](Wandabstieg.png) · [Auflösung](Todesflammen.png) · [Vorheriger Kampf ohne Brut](https://github.com/renatekremens2004-web/Projekt-Majoras-Mask/blob/ac7cbeb/media/Termina-Finale/Termina-Spinne-Finale-720p.mp4)

## Prüfung

Der [Spieltontest](Kampf-Nativ.json) vergleicht acht Ausschnitte der Fanfare mit dem dekodierten AAC-Ton. Der erste Anschlag und die erste sichtbare Flamme liegen 74 Millisekunden auseinander. Der frühere Dauerton des Effekts `0x28D5` fehlt in allen 34 geprüften Zeitfenstern. Beide Kanäle der Bossmusik V9 und des Jingles V4 bleiben bytegleich erhalten.

Für den [Abbruchtest](Brut-Wiedereintritt.json) wurde die Ebene bei 22 aktiven Jungspinnen verlassen. Beim Wiedereintritt wartete die Mutter mit voller Energie an der Mauer. Die Brut war zurückgesetzt und der Herzcontainer gesperrt.

## Siegesfanfare V4

Alle 114 Einsätze der sechs DS-Stimmen bleiben bei 100 BPM erhalten. Für die Klänge kommen ausschließlich Instrumente aus der PAL-ROM von Majora’s Mask zum Einsatz. Die Bläser haben kürzere Ausklänge. Die beiden Läufe sind im Stereobild getrennt, der MM-Chor unterstützt die Antwort eine Oktave tiefer. Die Basstöne enden vor dem nächsten Akkord. Auf dem verlängerten Schlussakkord erklingt einmal das MM-Becken aus Font 32, Schlagzeugklang 38. Der kurze Raumhall gibt dem Schluss mehr Platz und lässt den Bass weitgehend trocken.

Der [Hörvergleich](Level-Completed-V3-V4.mp3) spielt V3 und ab Sekunde 4,9 V4. Die [gemessene Lautheit](Jingle-Lautheit.json) beträgt −18,79 und −18,78 LUFS. Die MP3s sind separate Hörfassungen. Im Spiel läuft der Jingle einmal. Link kann den Herzcontainer nach dem Ausklang einsammeln.

Der [MIPS-Test](progress-tests.json) prüft die Freigabe der Modellpuffer, das einmalige Einsammeln und alle 256 Eingabewerte für die Speichermaske beim Zeitreset. Die [Bauanleitung](../../tools/ultimate-spider/README.md) beschreibt den Ablauf.

Ein [separater Emulatortest](Wiedereintritt.json) beginnt nach dem Sieg mit einem noch nicht eingesammelten Herzcontainer. Nach der Aufnahme und einem erneuten Feldwechsel bleiben Spinne und Belohnung verschwunden.

![Link erhält den Herzcontainer](Herzcontainer.png)
