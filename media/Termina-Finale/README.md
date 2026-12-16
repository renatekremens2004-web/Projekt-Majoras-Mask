# Die Vogelspinne in der Termina-Ebene

[Vollständiger Kampf](Termina-Spinne-Finale-720p.mp4) · [Die letzten 20 Sekunden](Termina-Spinne-Schluss-720p.mp4) · [Gesamtpatch für PAL Revision 1](../Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps) · [Siegesjingle V4](Level-Completed-MM-V4.mp3) · [Hörvergleich V3 und V4](Level-Completed-V3-V4.mp3)

Den BPS einmal auf das unveränderte europäische Original in Revision 1 anwenden. Alle bisherigen Änderungen sind enthalten. Die [Prüfsummen](preservation.json) beziehen sich auf die entpackte Z64-Datei. Das [Tenna-Paket](../Tenna/README.md) bleibt separat.

![Die Spinne löst sich im Spiel auf](Todesflammen.png)

[Bild vom Wandabstieg](Wandabstieg.png)

## Neuer Durchlauf

| Zeit | Ereignis |
|---|---|
| 4,3 s | Wandabstieg und Beginn der Bossmusik V9 |
| 19,7 s und 36,7 s | Die Spinne zieht sich zurück, Link folgt ihr |
| 50,6 s | Letzter Treffer und Beginn der Sterbeanimation |
| 52,17 s | Erste sichtbare Flamme unter dem Körper |
| 52,22 s | Erster Anschlag der Siegesfanfare V4 |
| 54,34 s | Die Spinne ist aufgelöst, die letzten Funken verglühen |
| 58,96 s | Link erhält den Herzcontainer |

Die Kurzfassung beginnt bei 45,08 s der vollständigen Aufnahme. Alle Bild- und Tonpakete stimmen mit dem Schluss der vollständigen MP4 überein.

Die Aufnahme stammt aus Mupen64Plus Next mit GLideN64. Das Spiel läuft mit der normalen Kamera im 4:3-Format. Die MP4 zeigt einen durchgehenden Versuch vom Anlauf bis zur Belohnung. Nur der Start vor der Spielersteuerung wurde entfernt. Der Ton stammt vollständig aus diesem Durchlauf. Für die AAC-Kodierung wurde der Pegel gleichmäßig um 2 dB abgesenkt.

Der private Teststart setzt Link vor die Mauer, mit 16 Herzen, Kokiri-Schwert, Schild, doppelter Abwehr und dem Begegnungszähler vor dem garantierten Auftreten. Das [Startprotokoll](start.json) bestätigt den Abgleich von Laufzeitcode, Modellen und Audio. Danach steuert ein Skript Link per Controller. Es wertet unter anderem Entfernung und Angriffsphase aus. Im Kampf wurden weder Lebenspunkte noch Schadenswerte oder Gegnerzustände geschrieben. Link landet 24 Treffer, nutzt den Schild, weicht aus und verfolgt die Spinne zweimal. Seine maximale Energie steigt von 16 auf 17 Herzen.

Die [frühere Aufnahme mit V6](../Termina-Spinne/Termina-Spinne-Kampf-720p.mp4) bleibt im Archiv. Die Bilder Gegenangriff und Aufloesung-Test stammen aus dem ersten Testdurchlauf. Die Bilder auf dieser Seite stammen aus dem veröffentlichten Durchlauf.

## Ton und Spielverhalten

Die neue Fanfare beginnt während der Auflösung. Der Abstand zwischen der ersten sichtbaren Flamme und dem ersten hörbaren Anschlag beträgt rund 45 ms. Das ist weniger als ein Bild dieser PAL-Aufnahme. Beim letzten Treffer blendet das Spiel die unveränderte Bossmusik V9 aus. Man hört den Todeslaut der Spinne und einmal den kurzen Auflösungseffekt.

Der anhaltende Dreiklang stammte vom Effekt `0x28D5` (NA_SE_EV_DOWN_TO_GROUND). Ein Kontrolllauf mit ausgetauschtem Aufprallgeräusch beseitigte den Ton. Der Austausch des Flammengeräuschs allein ließ ihn bestehen. Den üblichen Teleporteffekt `0x28A7` hat das Spiel in keinem der beiden Durchläufe angefordert. Der Aufpralleffekt entfällt im neuen Patch.

Im [Spieltontest](Kampf-Nativ.json) sind die acht Messungen der Fanfare im dekodierten AAC-Ton und die Kontrolle auf den früheren Dreiklang dokumentiert. Die Prüfung beginnt 4,75 Sekunden nach dem ersten Flammeneffekt. In der [vorherigen Aufnahme](https://github.com/renatekremens2004-web/Projekt-Majoras-Mask/blob/ec27a6f/media/Termina-Finale/Termina-Spinne-Finale-720p.mp4) enthielten alle 42 Messfenster von je einer Viertelsekunde den Dreiklang. In der neuen Aufnahme sind es 0 von 33.

## Siegesfanfare V4

Alle 114 Einsätze der sechs DS-Stimmen bleiben bei 100 BPM erhalten. Für die Klänge kommen ausschließlich Instrumente aus der PAL-ROM von Majora’s Mask zum Einsatz. Die Bläser haben kürzere Ausklänge. Die beiden Läufe sind im Stereobild getrennt, der MM-Chor unterstützt die Antwort eine Oktave tiefer. Die Basstöne enden vor dem nächsten Akkord. Auf dem verlängerten Schlussakkord erklingt einmal das MM-Becken aus Font 32, Schlagzeugklang 38. Der kurze Raumhall gibt dem Schluss mehr Platz und lässt den Bass weitgehend trocken.

Der [Hörvergleich](Level-Completed-V3-V4.mp3) spielt V3 und ab Sekunde 4,9 V4. Die [gemessene Lautheit](Jingle-Lautheit.json) beträgt −18,79 und −18,78 LUFS. Die MP3s sind separate Hörfassungen. Im Spiel läuft der Jingle einmal. Link kann den Herzcontainer nach dem Ausklang einsammeln.

Der [MIPS-Test](progress-tests.json) prüft die Freigabe der Modellpuffer, das einmalige Einsammeln und alle 256 Eingabewerte für die Speichermaske beim Zeitreset. Die [Bauanleitung](../../tools/ultimate-spider/README.md) beschreibt den Ablauf.

Ein [separater Emulatortest](Wiedereintritt.json) beginnt nach dem Sieg mit einem noch nicht eingesammelten Herzcontainer. Nach der Aufnahme und einem erneuten Feldwechsel bleiben Spinne und Belohnung verschwunden.

![Link erhält den Herzcontainer](Herzcontainer.png)
